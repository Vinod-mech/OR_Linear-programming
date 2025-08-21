import re
from typing import Dict, List, Any

class InputParser:
    def __init__(self):
        pass
    
    def parse_problem(self, problem_type: str, obj_coeffs: str, 
                     constraints: List[Dict[str, Any]], non_negativity: bool) -> Dict[str, Any]:
        """Parse user input into standard LP problem format"""
        try:
            # Parse objective function coefficients
            objective = self._parse_coefficients(obj_coeffs)
            if not objective:
                return {'error': 'Invalid objective function coefficients'}
            
            # Parse constraints
            parsed_constraints = []
            constraint_types = []
            rhs_values = []
            
            for constraint in constraints:
                coeffs = self._parse_coefficients(constraint['coefficients'])
                if not coeffs:
                    return {'error': f'Invalid constraint coefficients: {constraint["coefficients"]}'}
                
                # Ensure same number of variables
                if len(coeffs) != len(objective):
                    return {'error': 'Number of variables must be consistent across objective and constraints'}
                
                parsed_constraints.append(coeffs)
                constraint_types.append(self._convert_constraint_type(constraint['type']))
                rhs_values.append(float(constraint['rhs']))
            
            # Validate RHS values for feasibility
            for i, (constraint_type, rhs) in enumerate(zip(constraint_types, rhs_values)):
                if constraint_type in ['<=', '='] and rhs < 0:
                    # This might indicate infeasibility or need for reformulation
                    pass  # Allow negative RHS for now
            
            return {
                'type': problem_type.lower(),
                'objective': objective,
                'constraints': parsed_constraints,
                'constraint_types': constraint_types,
                'rhs': rhs_values,
                'non_negativity': non_negativity,
                'error': None
            }
            
        except Exception as e:
            return {'error': f'Error parsing problem: {str(e)}'}
    
    def _parse_coefficients(self, coeffs_str: str) -> List[float]:
        """Parse coefficient string into list of floats"""
        try:
            if not coeffs_str.strip():
                return []
            
            # Split by comma and parse each coefficient
            coeffs = []
            for coeff in coeffs_str.split(','):
                coeff = coeff.strip()
                if coeff:
                    # Handle fractions like 1/2
                    if '/' in coeff:
                        parts = coeff.split('/')
                        if len(parts) == 2:
                            coeffs.append(float(parts[0]) / float(parts[1]))
                        else:
                            return []
                    else:
                        coeffs.append(float(coeff))
            
            return coeffs
            
        except (ValueError, ZeroDivisionError):
            return []
    
    def _convert_constraint_type(self, type_symbol: str) -> str:
        """Convert constraint type symbol to standard form"""
        if type_symbol == '≤':
            return '<='
        elif type_symbol == '≥':
            return '>='
        elif type_symbol == '=':
            return '='
        else:
            return type_symbol
    
    def validate_problem_structure(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the overall problem structure"""
        if problem.get('error'):
            return problem
        
        # Check for empty constraints
        if not problem['constraints']:
            return {'error': 'At least one constraint is required'}
        
        # Check for consistent variable count
        num_vars = len(problem['objective'])
        for constraint in problem['constraints']:
            if len(constraint) != num_vars:
                return {'error': 'All constraints must have the same number of variables as the objective function'}
        
        # Check for valid constraint types
        valid_types = ['<=', '>=', '=']
        for constraint_type in problem['constraint_types']:
            if constraint_type not in valid_types:
                return {'error': f'Invalid constraint type: {constraint_type}'}
        
        return problem
    
    def parse_expression(self, expression: str) -> Dict[str, Any]:
        """Parse mathematical expression like '3*x1 + 2*x2 - 5*x3'"""
        try:
            # Remove spaces
            expression = re.sub(r'\s+', '', expression)
            
            # Find all variable terms
            pattern = r'([+-]?)(\d*\.?\d*)(\*?)([xX]\d+)'
            matches = re.findall(pattern, expression)
            
            variables = {}
            for sign, coeff, mult, var in matches:
                # Parse coefficient
                if coeff == '':
                    coeff = 1.0
                else:
                    coeff = float(coeff)
                
                # Apply sign
                if sign == '-':
                    coeff = -coeff
                
                # Extract variable index
                var_index = int(re.findall(r'\d+', var)[0])
                
                variables[f'x{var_index}'] = coeff
            
            return {'variables': variables, 'error': None}
            
        except Exception as e:
            return {'variables': {}, 'error': f'Error parsing expression: {str(e)}'}
