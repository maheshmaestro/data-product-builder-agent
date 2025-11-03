"""
Developer Agent - Creates the data product from identified attributes.
"""
import pandas as pd
import re
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
from .base_agent import BaseAgent
from .data_handler import DataHandler


class DeveloperAgent(BaseAgent):
    """Agent that creates the data product from identified attributes."""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        super().__init__("DeveloperAgent", config)
        self.output_format = config.get('output_format', 'csv') if config else 'csv'
        
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create the data product from identified attributes.
        
        Context should contain:
        - data_product_spec: Specification from analysis agent
        - data_handler: DataHandler instance
        - output_path: Path to save the data product
        
        Returns:
            Dictionary containing:
            - output_file: Path to created data product
            - record_count: Number of records in data product
            - columns: List of columns in data product
        """
        self.update_status("developing")
        
        # Validate input
        required_keys = ['data_product_spec', 'data_handler']
        if not self.validate_input(context, required_keys):
            self.update_status("error")
            return {'error': 'Missing required keys in context'}
        
        spec = context['data_product_spec']
        data_handler: DataHandler = context['data_handler']
        output_path = context.get('output_path', './data/output')
        business_requirement = context.get('business_requirement', '')
        
        self.log("Starting data product creation...")
        
        # Extract required information from spec
        required_attributes = spec.get('required_attributes', [])
        attribute_sources = spec.get('attribute_sources', {})
        join_keys = spec.get('join_keys', [])
        
        if not required_attributes:
            self.update_status("error")
            return {'error': 'No required attributes specified in spec'}
        
        # Extract business rules from requirement
        business_rules = self._extract_business_rules(business_requirement)
        
        # Build the data product
        try:
            data_product = self._build_data_product(
                required_attributes,
                attribute_sources,
                join_keys,
                data_handler,
                business_rules
            )
            
            # Save the data product
            output_file = self._save_data_product(
                data_product,
                output_path,
                context.get('product_name', 'data_product')
            )
            
            self.results = {
                'output_file': str(output_file),
                'record_count': len(data_product),
                'columns': list(data_product.columns),
                'shape': data_product.shape,
                'data_types': data_product.dtypes.to_dict()
            }
            
            self.log(f"Data product created successfully: {len(data_product)} records, {len(data_product.columns)} columns")
            self.update_status("completed")
            
            return self.results
            
        except KeyboardInterrupt:
            self.log("Process interrupted by user", "WARNING")
            self.update_status("interrupted")
            return {'error': 'Process interrupted'}
        except MemoryError:
            self.log("Out of memory - dataset too large for cross join", "ERROR")
            self.update_status("error")
            return {'error': 'Out of memory - consider specifying join keys to avoid cross joins'}
        except Exception as e:
            self.log(f"Error creating data product: {str(e)}", "ERROR")
            import traceback
            self.log(f"Traceback: {traceback.format_exc()}", "ERROR")
            self.update_status("error")
            return {'error': str(e)}
    
    def _extract_business_rules(self, requirement: str) -> Dict[str, Any]:
        """
        Extract business rules from requirement (e.g., date filters, conditions).
        
        Args:
            requirement: Business requirement text
            
        Returns:
            Dictionary of business rules
        """
        rules = {
            'date_filters': [],
            'time_periods': [],
            'conditions': []
        }
        
        requirement_lower = requirement.lower()
        
        # Extract time periods (e.g., "next 2 weeks", "next 30 days")
        time_patterns = [
            (r'next\s+(\d+)\s+weeks?', lambda x: timedelta(weeks=int(x))),
            (r'next\s+(\d+)\s+days?', lambda x: timedelta(days=int(x))),
            (r'next\s+(\d+)\s+months?', lambda x: timedelta(days=int(x)*30)),
        ]
        
        for pattern, converter in time_patterns:
            match = re.search(pattern, requirement_lower)
            if match:
                period = converter(match.group(1))
                rules['time_periods'].append({
                    'type': 'next_period',
                    'period': period,
                    'start': datetime.now(),
                    'end': datetime.now() + period
                })
        
        # Extract holiday season period
        if 'holiday' in requirement_lower or 'upcoming holiday' in requirement_lower:
            # Typical holiday season: November to December
            current_date = datetime.now()
            year = current_date.year
            # For "upcoming" holiday, use next year if we're past December
            if current_date.month >= 11:
                holiday_start = datetime(year, 11, 1)
                holiday_end = datetime(year, 12, 31)
            else:
                # If before November, use current year
                holiday_start = datetime(year, 11, 1)
                holiday_end = datetime(year, 12, 31)
            
            rules['time_periods'].append({
                'type': 'holiday_season',
                'start': holiday_start,
                'end': holiday_end
            })
        
        # Extract keywords for filtering
        if 'weather' in requirement_lower or 'disruption' in requirement_lower:
            rules['conditions'].append('weather_analysis')
        
        if 'order' in requirement_lower or 'forecast' in requirement_lower:
            rules['conditions'].append('order_forecast_analysis')
        
        if 'promotion' in requirement_lower and ('online' in requirement_lower or 'instore' in requirement_lower):
            rules['conditions'].append('promotion_channel_analysis')
        
        if 'customer' in requirement_lower and 'demographic' in requirement_lower:
            rules['conditions'].append('customer_demographic_analysis')
        
        return rules
    
    def _build_data_product(
        self,
        required_attributes: List[str],
        attribute_sources: Dict[str, List[str]],
        join_keys: List[str],
        data_handler: DataHandler,
        business_rules: Optional[Dict[str, Any]] = None
    ) -> pd.DataFrame:
        """
        Build the data product by selecting and joining data from multiple datasets.
        
        Args:
            required_attributes: List of required attributes
            attribute_sources: Mapping of attributes to source datasets
            join_keys: List of potential join keys
            data_handler: DataHandler instance
            business_rules: Optional business rules for filtering and processing
            
        Returns:
            Combined DataFrame
        """
        business_rules = business_rules or {}
        # Prioritize important datasets (Customer, Promotion) if in business rules
        prioritized_datasets = set()
        if business_rules.get('conditions'):
            if 'customer_demographic_analysis' in business_rules['conditions']:
                prioritized_datasets.add('Customer')
                prioritized_datasets.add('customers')
            if 'promotion_channel_analysis' in business_rules['conditions']:
                prioritized_datasets.add('Promotion')
        
        # Group attributes by dataset
        dataset_attributes = {}
        for attr, datasets in attribute_sources.items():
            # Use the first available dataset for each attribute, prioritizing important datasets
            if datasets:
                # Prefer prioritized datasets
                prioritized = [ds for ds in datasets if ds in prioritized_datasets]
                source_dataset = prioritized[0] if prioritized else datasets[0]
                
                if source_dataset not in dataset_attributes:
                    dataset_attributes[source_dataset] = []
                dataset_attributes[source_dataset].append(attr)
        
        # Load and select attributes from each dataset
        dataset_dfs = {}
        for dataset_name, attributes in dataset_attributes.items():
            df = data_handler.get_dataset(dataset_name)
            if df is None:
                self.log(f"Dataset '{dataset_name}' not found, skipping", "WARNING")
                continue
            
            # Select only the attributes we need from this dataset
            available_attributes = [attr for attr in attributes if attr in df.columns]
            if available_attributes:
                dataset_dfs[dataset_name] = df[available_attributes].copy()
                self.log(f"Selected {len(available_attributes)} attributes from '{dataset_name}'")
        
        # For promotion channel analysis, ensure Promotion data is included
        if 'promotion_channel_analysis' in business_rules.get('conditions', []):
            promotion_df = data_handler.get_dataset('Promotion')
            if promotion_df is not None:
                # Add Promotion data with relevant columns
                promo_cols = ['PromotionID', 'Channel', 'Type', 'StartDate', 'EndDate', 'ProductID', 'Budget']
                available_cols = [col for col in promo_cols if col in promotion_df.columns]
                if available_cols:
                    # Ensure ProductID is included - it's critical for joining
                    if 'ProductID' not in available_cols and 'ProductID' in promotion_df.columns:
                        available_cols.append('ProductID')
                    
                    if 'Promotion' in dataset_dfs:
                        # Merge with existing Promotion data if any
                        dataset_dfs['Promotion'] = dataset_dfs['Promotion'].merge(
                            promotion_df[available_cols],
                            on='ProductID' if 'ProductID' in dataset_dfs['Promotion'].columns else 'PromotionID',
                            how='outer',
                            suffixes=('', '_new')
                        )
                    else:
                        dataset_dfs['Promotion'] = promotion_df[available_cols].copy()
                    self.log(f"Added/Updated Promotion dataset with {len(available_cols)} columns for channel analysis")
        
        if not dataset_dfs:
            raise ValueError("No valid datasets found to build data product")
        
        # Join datasets
        data_product = self._join_datasets(dataset_dfs, join_keys)
        
        # Ensure all required attributes are present
        missing_attributes = [attr for attr in required_attributes if attr not in data_product.columns]
        if missing_attributes:
            self.log(f"Warning: Missing attributes: {missing_attributes}", "WARNING")
        
        # Reorder columns to match required attributes order (as much as possible)
        existing_attributes = [attr for attr in required_attributes if attr in data_product.columns]
        other_attributes = [col for col in data_product.columns if col not in existing_attributes]
        data_product = data_product[existing_attributes + other_attributes]
        
        # Apply business rules (date filters, conditions)
        # Apply customer and promotion analysis BEFORE other filters to ensure data is available
        business_rules_applied = business_rules.copy() if business_rules else {}
        conditions = business_rules_applied.get('conditions', [])
        
        # If both customer and promotion analysis are needed, apply them in order
        if 'customer_demographic_analysis' in conditions:
            data_product = self._apply_customer_demographic_analysis(data_product, data_handler)
        
        if 'promotion_channel_analysis' in conditions:
            data_product = self._apply_promotion_channel_analysis(data_product, data_handler)
        
        # Apply other business rules (date filters, etc.)
        data_product = self._apply_business_rules(data_product, business_rules, data_handler, skip_conditions=True)
        
        return data_product
    
    def _apply_business_rules(
        self,
        df: pd.DataFrame,
        business_rules: Dict[str, Any],
        data_handler: DataHandler,
        skip_conditions: bool = False
    ) -> pd.DataFrame:
        """
        Apply business rules to filter and process the data product.
        
        Args:
            df: Combined DataFrame
            business_rules: Business rules extracted from requirement
            data_handler: DataHandler instance
            
        Returns:
            Filtered and processed DataFrame
        """
        original_count = len(df)
        
        # Apply time period filters
        if business_rules.get('time_periods'):
            # Check if holiday season period exists
            holiday_periods = [p for p in business_rules['time_periods'] if p.get('type') == 'holiday_season']
            if holiday_periods:
                df = self._apply_holiday_season_filter(df, holiday_periods, data_handler)
                filtered_count = len(df)
                if filtered_count < original_count:
                    self.log(f"Applied holiday season filter: {original_count} -> {filtered_count} records")
            
            # Apply other date filters
            other_periods = [p for p in business_rules['time_periods'] if p.get('type') != 'holiday_season']
            if other_periods:
                df = self._apply_date_filters(df, other_periods)
                filtered_count = len(df)
                if filtered_count < original_count:
                    self.log(f"Applied date filter: {original_count} -> {filtered_count} records")
        
        # Apply conditional filters (skip if already applied)
        if not skip_conditions:
            for condition in business_rules.get('conditions', []):
                if condition == 'weather_analysis':
                    df = self._apply_weather_analysis(df, data_handler)
                elif condition == 'order_forecast_analysis':
                    df = self._apply_order_forecast_analysis(df, data_handler)
                elif condition == 'promotion_channel_analysis':
                    df = self._apply_promotion_channel_analysis(df, data_handler)
                elif condition == 'customer_demographic_analysis':
                    df = self._apply_customer_demographic_analysis(df, data_handler)
        
        return df
    
    def _apply_date_filters(self, df: pd.DataFrame, time_periods: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Apply date filters based on time periods.
        
        Args:
            df: DataFrame to filter
            time_periods: List of time period definitions
            
        Returns:
            Filtered DataFrame
        """
        if not time_periods:
            return df
        
        # Find date columns
        date_columns = []
        for col in df.columns:
            col_lower = str(col).lower()
            # Look for common date column patterns (exclude 'forecasteddemand' type columns)
            if any(term in col_lower for term in ['date', 'time', 'period']) and 'demand' not in col_lower:
                # Try to convert to datetime
                try:
                    sample = df[col].dropna().head(10)
                    if len(sample) > 0:
                        pd.to_datetime(sample, errors='raise')
                        date_columns.append(col)
                except:
                    pass
        
        # If no explicit date columns found, try all columns that might be dates
        if not date_columns:
            for col in df.columns:
                col_lower = str(col).lower()
                if any(term in col_lower for term in ['date', 'time']):
                    try:
                        sample = df[col].dropna().head(10)
                        if len(sample) > 0:
                            test_dates = pd.to_datetime(sample, errors='coerce')
                            # If at least 50% can be converted, consider it a date column
                            if test_dates.notna().sum() / len(sample) >= 0.5:
                                date_columns.append(col)
                    except:
                        pass
        
        if not date_columns:
            self.log("No date columns found for filtering - skipping date filter", "WARNING")
            return df
        
        # Apply filters for each time period
        for period_info in time_periods:
            if period_info.get('type') == 'next_period':
                start_date = period_info.get('start')
                end_date = period_info.get('end')
                
                # Try each date column until we find one that works
                filtered = False
                for date_col in date_columns:
                    try:
                        df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
                        original_count = len(df)
                        mask = (df[date_col] >= start_date) & (df[date_col] <= end_date)
                        filtered_df = df[mask].copy()
                        
                        # Only apply filter if it returns some records (at least 10% of original)
                        if len(filtered_df) > 0 and len(filtered_df) >= original_count * 0.1:
                            df = filtered_df
                            self.log(f"Filtered by date column '{date_col}' for period {start_date.date()} to {end_date.date()}: {original_count} -> {len(df)} records")
                            filtered = True
                            break
                        else:
                            self.log(f"Date filter on '{date_col}' returned {len(filtered_df)} records (too few), trying next column", "WARNING")
                    except Exception as e:
                        self.log(f"Error applying date filter on '{date_col}': {str(e)}", "WARNING")
                        continue
                
                if not filtered:
                    self.log(f"Could not apply date filter - no date column produced valid results for period {start_date.date()} to {end_date.date()}", "WARNING")
        
        return df
    
    def _apply_holiday_season_filter(
        self,
        df: pd.DataFrame,
        holiday_periods: List[Dict[str, Any]],
        data_handler: DataHandler
    ) -> pd.DataFrame:
        """
        Apply holiday season filter to promotions and sales data.
        
        Args:
            df: DataFrame to filter
            holiday_periods: List of holiday season period definitions
            data_handler: DataHandler instance
            
        Returns:
            Filtered DataFrame
        """
        if not holiday_periods:
            return df
        
        period_info = holiday_periods[0]  # Use first holiday period
        start_date = period_info.get('start')
        end_date = period_info.get('end')
        
        # Try to filter on promotion dates
        promo_df = data_handler.get_dataset('Promotion')
        if promo_df is not None and 'StartDate' in promo_df.columns and 'EndDate' in promo_df.columns:
            try:
                promo_df['StartDate'] = pd.to_datetime(promo_df['StartDate'], errors='coerce')
                promo_df['EndDate'] = pd.to_datetime(promo_df['EndDate'], errors='coerce')
                
                # Filter promotions in holiday season
                mask = (
                    ((promo_df['StartDate'] >= start_date) & (promo_df['StartDate'] <= end_date)) |
                    ((promo_df['EndDate'] >= start_date) & (promo_df['EndDate'] <= end_date)) |
                    ((promo_df['StartDate'] <= start_date) & (promo_df['EndDate'] >= end_date))
                )
                holiday_promos = promo_df[mask]
                
                # Filter df based on holiday promotions if we have promotion data
                if len(holiday_promos) > 0:
                    if 'PromotionID' in df.columns:
                        df = df[df['PromotionID'].isin(holiday_promos['PromotionID'].tolist())]
                        self.log(f"Filtered for holiday season ({start_date.date()} to {end_date.date()}): {len(holiday_promos)} promotions matched")
                    elif 'ProductID' in df.columns and 'ProductID' in holiday_promos.columns:
                        holiday_products = holiday_promos['ProductID'].unique().tolist()
                        df = df[df['ProductID'].isin(holiday_products)]
                        self.log(f"Filtered for holiday season ({start_date.date()} to {end_date.date()}): {len(holiday_products)} products with holiday promotions")
                    else:
                        # If no direct join, just log - don't filter
                        self.log(f"Holiday season filter found {len(holiday_promos)} promotions, but no join key available - applying later", "WARNING")
                else:
                    self.log(f"No promotions found in holiday season ({start_date.date()} to {end_date.date()}) - showing all promotions", "WARNING")
                
            except Exception as e:
                self.log(f"Error applying holiday season filter: {str(e)}", "WARNING")
        
        return df
    
    def _apply_weather_analysis(self, df: pd.DataFrame, data_handler: DataHandler) -> pd.DataFrame:
        """
        Apply weather disruption analysis from external factors.
        
        Args:
            df: DataFrame to analyze
            data_handler: DataHandler instance
            
        Returns:
            DataFrame with weather analysis applied
        """
        # Try to get ExternalFactors dataset
        ext_factors_df = data_handler.get_dataset('ExternalFactors')
        if ext_factors_df is None:
            self.log("ExternalFactors dataset not found for weather analysis", "WARNING")
            return df
        
        # Look for weather-related columns
        weather_cols = [col for col in ext_factors_df.columns 
                       if any(term in str(col).lower() for term in ['weather', 'disruption', 'storm', 'rain', 'snow'])]
        
        if weather_cols:
            # Join with external factors if there's a common key
            common_cols = set(df.columns) & set(ext_factors_df.columns)
            if common_cols:
                join_key = list(common_cols)[0]
                df = df.merge(
                    ext_factors_df[list(common_cols) + weather_cols],
                    on=join_key,
                    how='left',
                    suffixes=('', '_external')
                )
                self.log(f"Added weather analysis from ExternalFactors using key '{join_key}'")
        
        return df
    
    def _apply_order_forecast_analysis(self, df: pd.DataFrame, data_handler: DataHandler) -> pd.DataFrame:
        """
        Apply order and forecast analysis to identify products needing orders.
        
        Args:
            df: DataFrame to analyze
            data_handler: DataHandler instance
            
        Returns:
            DataFrame with order forecast analysis
        """
        # This can be enhanced based on specific business logic
        # For now, ensure forecast and order-related columns are included
        forecast_df = data_handler.get_dataset('Forecast')
        if forecast_df is not None:
            # Ensure forecast data is included
            common_cols = set(df.columns) & set(forecast_df.columns)
            if common_cols:
                join_key = list(common_cols)[0]
                df = df.merge(
                    forecast_df,
                    on=join_key,
                    how='left',
                    suffixes=('', '_forecast')
                )
                self.log(f"Added forecast analysis using key '{join_key}'")
        
        return df
    
    def _apply_promotion_channel_analysis(self, df: pd.DataFrame, data_handler: DataHandler) -> pd.DataFrame:
        """
        Apply promotion channel analysis (Online vs In-store).
        
        Args:
            df: DataFrame to analyze
            data_handler: DataHandler instance
            
        Returns:
            DataFrame with promotion channel analysis
        """
        promotion_df = data_handler.get_dataset('Promotion')
        if promotion_df is None:
            self.log("Promotion dataset not found", "WARNING")
            return df
        
        # Check if Channel column exists
        if 'Channel' not in promotion_df.columns:
            self.log("Channel column not found in Promotion dataset", "WARNING")
            return df
        
        # Strategy 1: Direct join if there's a common key (ProductID, PromotionID)
        common_cols = set(df.columns) & set(promotion_df.columns)
        if common_cols:
            # Prefer ProductID or PromotionID if available
            preferred_keys = ['ProductID', 'PromotionID']
            join_key = None
            for key in preferred_keys:
                if key in common_cols:
                    join_key = key
                    break
            if not join_key:
                join_key = list(common_cols)[0]
            
            # Select relevant promotion columns
            promo_cols = ['PromotionID', 'Channel', 'Type', 'StartDate', 'EndDate', 'Budget']
            available_cols = [col for col in promo_cols if col in promotion_df.columns]
            if join_key not in available_cols and join_key in promotion_df.columns:
                available_cols.insert(0, join_key)
            
            df = df.merge(
                promotion_df[[join_key] + [col for col in available_cols if col != join_key]],
                on=join_key,
                how='left',
                suffixes=('', '_promotion')
            )
            self.log(f"Added promotion channel analysis using key '{join_key}'")
        
        # Strategy 2: If no direct join key, use SalesTransaction as bridge
        if 'ProductID' not in df.columns:
            sales_df = data_handler.get_dataset('SalesTransaction')
            if sales_df is not None and 'ProductID' in sales_df.columns:
                # Find a join key to connect with SalesTransaction
                sales_common = set(df.columns) & set(sales_df.columns)
                
                if 'CustomerID' in sales_common:
                    # Join SalesTransaction to get ProductID
                    temp_df = df.merge(
                        sales_df[['CustomerID', 'ProductID']].drop_duplicates(),
                        on='CustomerID',
                        how='left'
                    )
                elif sales_common:
                    # Try any common key
                    bridge_key = list(sales_common)[0]
                    sales_cols = [bridge_key, 'ProductID']
                    if 'CustomerID' in sales_df.columns:
                        sales_cols.append('CustomerID')
                    
                    temp_df = df.merge(
                        sales_df[sales_cols].drop_duplicates(),
                        on=bridge_key,
                        how='left'
                    )
                else:
                    temp_df = df
                
                # Now join Promotion using ProductID
                if 'ProductID' in temp_df.columns:
                    promo_cols = ['PromotionID', 'Channel', 'Type', 'StartDate', 'EndDate', 'Budget', 'ProductID']
                    available_cols = [col for col in promo_cols if col in promotion_df.columns]
                    
                    df = temp_df.merge(
                        promotion_df[available_cols],
                        on='ProductID',
                        how='left',
                        suffixes=('', '_promotion')
                    )
                    self.log("Added promotion channel analysis via SalesTransaction bridge")
        
        return df
    
    def _apply_customer_demographic_analysis(self, df: pd.DataFrame, data_handler: DataHandler) -> pd.DataFrame:
        """
        Apply customer demographic analysis.
        
        Args:
            df: DataFrame to analyze
            data_handler: DataHandler instance
            
        Returns:
            DataFrame with customer demographic analysis
        """
        customer_df = data_handler.get_dataset('Customer')
        if customer_df is None:
            # Try alternative name
            customer_df = data_handler.get_dataset('customers')
        
        if customer_df is None:
            self.log("Customer dataset not found", "WARNING")
            return df
        
        # Select relevant customer columns
        customer_cols = ['CustomerID', 'Demographics', 'LoyaltyStatus', 'PurchaseHistory']
        available_cols = [col for col in customer_cols if col in customer_df.columns]
        
        if not available_cols:
            self.log("No relevant customer columns found", "WARNING")
            return df
        
        # Find common key for joining (prefer CustomerID)
        common_cols = set(df.columns) & set(customer_df.columns)
        if 'CustomerID' in common_cols:
            join_key = 'CustomerID'
        elif common_cols:
            join_key = list(common_cols)[0]
        else:
            join_key = None
        
        if join_key:
            df = df.merge(
                customer_df[[join_key] + [col for col in available_cols if col != join_key]],
                on=join_key,
                how='left',
                suffixes=('', '_customer')
            )
            self.log(f"Added customer demographic analysis using key '{join_key}'")
        else:
            # Try to join via SalesTransaction as bridge
            sales_df = data_handler.get_dataset('SalesTransaction')
            if sales_df is not None and 'CustomerID' in sales_df.columns:
                # Find what key we can use to join with sales (ProductID, StoreID, etc.)
                sales_common = set(df.columns) & set(sales_df.columns)
                
                # Prefer ProductID if available (connects to Promotion)
                if 'ProductID' in sales_common:
                    bridge_key = 'ProductID'
                elif sales_common:
                    bridge_key = list(sales_common)[0]
                else:
                    bridge_key = None
                
                if bridge_key:
                    # Join via sales transaction to get CustomerID
                    # Use drop_duplicates to reduce size
                    sales_bridge = sales_df[[bridge_key, 'CustomerID']].drop_duplicates()
                    temp_df = df.merge(
                        sales_bridge,
                        on=bridge_key,
                        how='left'
                    )
                    # Now join with customer
                    if 'CustomerID' in temp_df.columns:
                        customer_bridge = customer_df[['CustomerID'] + [col for col in available_cols if col != 'CustomerID']]
                        df = temp_df.merge(
                            customer_bridge,
                            on='CustomerID',
                            how='left',
                            suffixes=('', '_customer')
                        )
                        self.log(f"Added customer demographic analysis via SalesTransaction bridge using '{bridge_key}'")
                        self.log(f"Found {df['CustomerID'].notna().sum()} records with Customer data")
        
        return df
    
    def _join_datasets(
        self,
        dataset_dfs: Dict[str, pd.DataFrame],
        join_keys: List[str]
    ) -> pd.DataFrame:
        """
        Join multiple datasets together.
        
        Args:
            dataset_dfs: Dictionary of dataset names and DataFrames
            join_keys: List of potential join keys
            
        Returns:
            Joined DataFrame
        """
        if len(dataset_dfs) == 1:
            return list(dataset_dfs.values())[0]
        
        datasets_list = list(dataset_dfs.items())
        result_df = datasets_list[0][1].copy()
        
        # Try to find common join keys
        common_keys = None
        for key in join_keys:
            # Check if key exists in all datasets
            if all(key in df.columns for df in dataset_dfs.values()):
                common_keys = key
                break
        
        # If no join key found, try to find common column names
        if not common_keys:
            all_columns = [set(df.columns) for df in dataset_dfs.values()]
            common_columns = set.intersection(*all_columns)
            if common_columns:
                common_keys = list(common_columns)[0]
        
        # Join datasets
        for dataset_name, df in datasets_list[1:]:
            if common_keys:
                # Use the join key
                result_df = result_df.merge(
                    df,
                    on=common_keys,
                    how='outer',
                    suffixes=('', f'_{dataset_name}')
                )
                self.log(f"Joined '{dataset_name}' using key '{common_keys}'")
            else:
                # Avoid cross join if it would create too many rows
                current_rows = len(result_df)
                new_rows = len(df)
                estimated_result_rows = current_rows * new_rows
                
                # Limit cross join to prevent memory issues (max 1M rows)
                max_cross_join_rows = 1000000
                
                if estimated_result_rows > max_cross_join_rows:
                    self.log(f"Skipping join with '{dataset_name}' - would create {estimated_result_rows:,} rows (too large)", "WARNING")
                    self.log(f"Consider specifying a join key or reducing dataset sizes", "WARNING")
                    # Append as separate columns with NaN if needed, or skip entirely
                    continue
                else:
                    # Concatenate if no common key (might create cartesian product)
                    self.log(f"No common key found for '{dataset_name}', using cross join (will create {estimated_result_rows:,} rows)", "WARNING")
                    try:
                        # Try cross join (pandas 1.2.0+)
                        result_df = result_df.merge(df, how='cross', suffixes=('', f'_{dataset_name}'))
                    except (ValueError, TypeError):
                        # Fallback for older pandas versions - create cartesian product manually
                        result_df['__temp_key'] = 1
                        df['__temp_key'] = 1
                        result_df = result_df.merge(df, on='__temp_key', suffixes=('', f'_{dataset_name}'))
                        result_df = result_df.drop('__temp_key', axis=1)
        
        return result_df
    
    def _save_data_product(
        self,
        data_product: pd.DataFrame,
        output_path: str,
        product_name: str
    ) -> Path:
        """
        Save the data product to file.
        
        Args:
            data_product: DataFrame to save
            output_path: Output directory path
            product_name: Name for the output file
            
        Returns:
            Path to saved file
        """
        output_dir = Path(output_path)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        if self.output_format == 'csv':
            output_file = output_dir / f"{product_name}.csv"
            data_product.to_csv(output_file, index=False)
        elif self.output_format == 'parquet':
            output_file = output_dir / f"{product_name}.parquet"
            data_product.to_parquet(output_file, index=False)
        elif self.output_format == 'json':
            output_file = output_dir / f"{product_name}.json"
            data_product.to_json(output_file, orient='records', indent=2)
        elif self.output_format == 'xlsx':
            output_file = output_dir / f"{product_name}.xlsx"
            data_product.to_excel(output_file, index=False)
        else:
            # Default to CSV
            output_file = output_dir / f"{product_name}.csv"
            data_product.to_csv(output_file, index=False)
        
        self.log(f"Saved data product to {output_file}")
        return output_file

