import pandas as pd
from datetime import datetime
import re

class PlacementValidator:
    def __init__(self):
        self.errors = []
    
    def validate_file(self, filepath):
        """Validate placement file and return list of errors"""
        self.errors = []
        
        try:
            # Read file based on extension
            if filepath.endswith('.xlsx'):
                df = pd.read_excel(filepath)
            else:
                df = pd.read_csv(filepath)
            
            # Validate each row
            for index, row in df.iterrows():
                row_number = index + 2  # +2 because pandas is 0-indexed and we skip header
                self._validate_row(row, row_number)
            
            # Check for duplicate UCRNs
            self._validate_unique_ucrn(df)
            
        except Exception as e:
            self.errors.append({
                'row': 'File',
                'field': 'General',
                'message': f'Error reading file: {str(e)}'
            })
        
        return self.errors
    
    def _validate_row(self, row, row_number):
        """Validate individual row"""
        
        # Account Number validation
        account_number = row.get('Account Number', '')
        if pd.isna(account_number) or str(account_number).strip() == '':
            self.errors.append({
                'row': row_number,
                'field': 'Account Number',
                'message': 'Account Number must not be empty'
            })
        
        # UCRN validation
        ucrn = row.get('UCRN', '')
        if pd.isna(ucrn) or str(ucrn).strip() == '':
            self.errors.append({
                'row': row_number,
                'field': 'UCRN',
                'message': 'UCRN must not be empty'
            })
        
        # Date validations
        admit_date = self._parse_date(row.get('Admit Date'))
        discharge_date = self._parse_date(row.get('Discharge Date'))
        
        if admit_date is None and not pd.isna(row.get('Admit Date')):
            self.errors.append({
                'row': row_number,
                'field': 'Admit Date',
                'message': 'Admit Date must be a valid date'
            })
        
        if discharge_date is None and not pd.isna(row.get('Discharge Date')):
            self.errors.append({
                'row': row_number,
                'field': 'Discharge Date',
                'message': 'Discharge Date must be a valid date'
            })
        
        # Compare dates if both are valid
        if admit_date and discharge_date:
            if admit_date > discharge_date:
                self.errors.append({
                    'row': row_number,
                    'field': 'Admit Date',
                    'message': 'Admit Date must not be after Discharge Date'
                })
        
        # APR-DRG validation
        apr_drg = row.get('APR-DRG', '')
        if not pd.isna(apr_drg) and str(apr_drg).strip() != '':
            apr_drg_str = str(apr_drg).strip()
            if not (apr_drg_str.isdigit() and len(apr_drg_str) == 3):
                self.errors.append({
                    'row': row_number,
                    'field': 'APR-DRG',
                    'message': 'APR-DRG must be exactly 3 digits'
                })
        
        # SOI validation
        soi = row.get('SOI', '')
        if not pd.isna(soi) and str(soi).strip() != '':
            try:
                soi_int = int(float(str(soi)))
                if soi_int < 1 or soi_int > 4:
                    self.errors.append({
                        'row': row_number,
                        'field': 'SOI',
                        'message': 'SOI must be an integer between 1 and 4'
                    })
            except (ValueError, TypeError):
                self.errors.append({
                    'row': row_number,
                    'field': 'SOI',
                    'message': 'SOI must be an integer between 1 and 4'
                })
    
    def _validate_unique_ucrn(self, df):
        """Check for duplicate UCRNs"""
        if 'UCRN' in df.columns:
            # Remove empty/null UCRNs for duplicate check
            ucrn_series = df['UCRN'].dropna()
            ucrn_series = ucrn_series[ucrn_series.astype(str).str.strip() != '']
            
            duplicates = ucrn_series[ucrn_series.duplicated(keep=False)]
            
            for index, ucrn in duplicates.items():
                row_number = index + 2  # +2 because pandas is 0-indexed and we skip header
                self.errors.append({
                    'row': row_number,
                    'field': 'UCRN',
                    'message': f'UCRN "{ucrn}" is not unique (duplicate found)'
                })
    
    def _parse_date(self, date_value):
        """Parse date from various formats"""
        if pd.isna(date_value):
            return None
        
        date_str = str(date_value).strip()
        if date_str == '':
            return None
        
        # Common date formats to try
        date_formats = [
            '%Y-%m-%d',
            '%m/%d/%Y',
            '%m-%d-%Y',
            '%d/%m/%Y',
            '%d-%m-%Y',
            '%Y/%m/%d',
            '%m/%d/%y',
            '%m-%d-%y'
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        # Try pandas to_datetime as fallback
        try:
            return pd.to_datetime(date_str).date()
        except:
            return None
