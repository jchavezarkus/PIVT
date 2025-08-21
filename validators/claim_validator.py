import re
from datetime import datetime

class ClaimValidator:
    def __init__(self):
        self.errors = []
    
    def validate_file(self, filepath):
        """Validate claim file and return list of errors"""
        self.errors = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                lines = file.readlines()
            
            # Track validation flags
            has_nm1_il = False
            has_hi_abk_or_abf = False
            
            for line_number, line in enumerate(lines, 1):
                line = line.strip()
                if not line:
                    continue
                
                # Check for NM1*IL segment
                if line.startswith('NM1*IL'):
                    has_nm1_il = True
                
                # Check for CLM segment
                if line.startswith('CLM*'):
                    self._validate_clm_segment(line, line_number)
                
                # Check for DTP*472*D8 segment
                if line.startswith('DTP*472*D8*'):
                    self._validate_dtp_segment(line, line_number)
                
                # Check for HI*APR segment
                if line.startswith('HI*APR'):
                    self._validate_hi_apr_segment(line, line_number)
                
                # Check for HI*ABK or HI*ABF segments
                if line.startswith('HI*ABK') or line.startswith('HI*ABF'):
                    has_hi_abk_or_abf = True
            
            # Check required segments
            if not has_nm1_il:
                self.errors.append({
                    'row': 'File',
                    'field': 'NM1*IL',
                    'message': 'File must contain at least one NM1*IL segment'
                })
            
            if not has_hi_abk_or_abf:
                self.errors.append({
                    'row': 'File',
                    'field': 'HI*ABK/HI*ABF',
                    'message': 'File must contain at least one HI*ABK or HI*ABF segment'
                })
        
        except Exception as e:
            self.errors.append({
                'row': 'File',
                'field': 'General',
                'message': f'Error reading file: {str(e)}'
            })
        
        return self.errors
    
    def _validate_clm_segment(self, line, line_number):
        """Validate CLM segment"""
        fields = line.split('*')
        
        if len(fields) < 4:  # CLM + at least 3 fields
            self.errors.append({
                'row': line_number,
                'field': 'CLM*',
                'message': 'CLM segment must have at least 3 fields'
            })
            return
        
        # Check if second field is numeric
        second_field = fields[2].strip()
        if not self._is_numeric(second_field):
            self.errors.append({
                'row': line_number,
                'field': 'CLM*',
                'message': 'Second field in CLM segment must be numeric'
            })
    
    def _validate_dtp_segment(self, line, line_number):
        """Validate DTP*472*D8 segment"""
        fields = line.split('*')
        
        if len(fields) < 4:
            self.errors.append({
                'row': line_number,
                'field': 'DTP*472*D8*',
                'message': 'DTP*472*D8 segment is incomplete'
            })
            return
        
        date_field = fields[3].strip()
        if not self._is_valid_ccyymmdd_date(date_field):
            self.errors.append({
                'row': line_number,
                'field': 'DTP*472*D8*',
                'message': 'Date must follow CCYYMMDD format (e.g., 20231225)'
            })
    
    def _validate_hi_apr_segment(self, line, line_number):
        """Validate HI*APR segment"""
        # Extract the part after HI*APR
        apr_part = line[6:]  # Remove 'HI*APR'
        
        # Look for 3-digit pattern
        # The format might be HI*APR:123 or similar
        match = re.search(r'[:\*](\d+)', apr_part)
        if match:
            digits = match.group(1)
            if len(digits) != 3:
                self.errors.append({
                    'row': line_number,
                    'field': 'HI*APR',
                    'message': 'HI*APR segment must contain exactly 3 digits'
                })
        else:
            self.errors.append({
                'row': line_number,
                'field': 'HI*APR',
                'message': 'HI*APR segment must contain exactly 3 digits'
            })
    
    def _is_numeric(self, value):
        """Check if value is numeric (including decimals)"""
        try:
            float(value)
            return True
        except ValueError:
            return False
    
    def _is_valid_ccyymmdd_date(self, date_str):
        """Validate CCYYMMDD date format"""
        if len(date_str) != 8:
            return False
        
        if not date_str.isdigit():
            return False
        
        try:
            year = int(date_str[:4])
            month = int(date_str[4:6])
            day = int(date_str[6:8])
            
            # Basic range checks
            if year < 1900 or year > 2100:
                return False
            if month < 1 or month > 12:
                return False
            if day < 1 or day > 31:
                return False
            
            # Try to create actual date to validate
            datetime(year, month, day)
            return True
        except ValueError:
            return False
