from typing import Dict, List, Any

class ProblemFormatter:
    def __init__(self):
        pass
    
    def format_problem(self, problem: Dict[str, Any]) -> str:
        """Format problem in mathematical notation"""
        try:
            formatted = ""
            
            # Problem type
            if problem['type'] == 'maximize':
                formatted += "**Maximize:**\n\n"
            else:
                formatted += "**Minimize:**\n\n"
            
            # Objective function
            obj_str = self._format_linear_expression(problem['objective'], 'x')
            formatted += f"Z = {obj_str}\n\n"
            
            # Constraints
            formatted += "**Subject to:**\n\n"
            
            for i, (constraint, constraint_type, rhs) in enumerate(
                zip(problem['constraints'], problem['constraint_types'], problem['rhs'])
            ):
                constraint_str = self._format_linear_expression(constraint, 'x')
                formatted += f"{i+1}. {constraint_str} {self._format_constraint_type(constraint_type)} {rhs}\n\n"
            
            # Non-negativity constraints
            if problem.get('non_negativity', True):
                num_vars = len(problem['objective'])
                var_list = ", ".join([f"x₍{i+1}₎" for i in range(num_vars)])
                formatted += f"**Non-negativity:** {var_list} ≥ 0\n\n"
            
            return formatted
            
        except Exception as e:
            return f"Error formatting problem: {str(e)}"
    
    def _format_linear_expression(self, coefficients: List[float], var_prefix: str) -> str:
        """Format linear expression from coefficients"""
        terms = []
        
        for i, coeff in enumerate(coefficients):
            var_name = f"{var_prefix}₍{i+1}₎"
            
            if coeff == 0:
                continue
            elif coeff == 1:
                if i == 0:
                    terms.append(var_name)
                else:
                    terms.append(f" + {var_name}")
            elif coeff == -1:
                terms.append(f" - {var_name}")
            elif coeff > 0:
                if i == 0:
                    terms.append(f"{self._format_number(coeff)}{var_name}")
                else:
                    terms.append(f" + {self._format_number(coeff)}{var_name}")
            else:  # coeff < 0
                terms.append(f" - {self._format_number(abs(coeff))}{var_name}")
        
        if not terms:
            return "0"
        
        expression = "".join(terms)
        
        # Clean up leading plus sign
        if expression.startswith(" + "):
            expression = expression[3:]
        
        return expression
    
    def _format_number(self, num: float) -> str:
        """Format number for display"""
        if num == int(num):
            return str(int(num))
        else:
            return f"{num:.4g}"
    
    def _format_constraint_type(self, constraint_type: str) -> str:
        """Convert constraint type to proper symbol"""
        if constraint_type == '<=':
            return '≤'
        elif constraint_type == '>=':
            return '≥'
        elif constraint_type == '=':
            return '='
        else:
            return constraint_type
    
    def format_tableau(self, tableau: List[List[float]], 
                      variable_names: List[str], 
                      basic_variables: List[str]) -> str:
        """Format simplex tableau for display"""
        try:
            # Create header
            header = ["Basic"] + variable_names + ["RHS"]
            
            # Create rows
            rows = []
            for i, row in enumerate(tableau[:-1]):  # Exclude objective row
                if i < len(basic_variables):
                    basic_var = basic_variables[i]
                else:
                    basic_var = f"Row {i+1}"
                
                formatted_row = [basic_var] + [self._format_number(val) for val in row]
                rows.append(formatted_row)
            
            # Add objective row
            obj_row = ["Z"] + [self._format_number(val) for val in tableau[-1]]
            rows.append(obj_row)
            
            # Create formatted table string
            formatted = self._create_table_string(header, rows)
            return formatted
            
        except Exception as e:
            return f"Error formatting tableau: {str(e)}"
    
    def _create_table_string(self, header: List[str], rows: List[List[str]]) -> str:
        """Create a formatted table string"""
        # Calculate column widths
        all_rows = [header] + rows
        col_widths = []
        
        for col in range(len(header)):
            max_width = max(len(str(row[col])) for row in all_rows)
            col_widths.append(max(max_width, 8))  # Minimum width of 8
        
        # Create separator line
        separator = "+" + "+".join(["-" * (width + 2) for width in col_widths]) + "+"
        
        # Format header
        header_line = "|" + "|".join([f" {header[i]:^{col_widths[i]}} " for i in range(len(header))]) + "|"
        
        # Format rows
        formatted_rows = []
        for row in rows:
            row_line = "|" + "|".join([f" {row[i]:>{col_widths[i]}} " for i in range(len(row))]) + "|"
            formatted_rows.append(row_line)
        
        # Combine all parts
        table_lines = [separator, header_line, separator] + formatted_rows + [separator]
        
        return "\n".join(table_lines)
    
    def format_solution(self, variables: Dict[str, float], objective_value: float, 
                       problem_type: str) -> str:
        """Format final solution"""
        formatted = "**Optimal Solution:**\n\n"
        
        # Variables
        for var, value in variables.items():
            formatted += f"{var} = {self._format_number(value)}\n"
        
        # Objective value
        formatted += f"\n**Objective Value:**\n"
        formatted += f"Z = {self._format_number(objective_value)}\n"
        
        return formatted
    
    def format_step_explanation(self, step_type: str, details: Dict[str, Any]) -> str:
        """Format explanation for each solution step"""
        if step_type == "initial_setup":
            return "Set up the initial simplex tableau with slack variables added to convert inequalities to equalities."
        
        elif step_type == "iteration":
            entering = details.get('entering_variable', 'unknown')
            leaving = details.get('leaving_variable', 'unknown')
            return f"Iteration {details.get('iteration', 0)}: Enter {entering}, Leave {leaving}. Perform pivot operation."
        
        elif step_type == "optimal":
            return "All coefficients in the objective row are non-negative. Optimal solution found."
        
        elif step_type == "unbounded":
            return "No positive entries in the entering variable column. Problem is unbounded."
        
        elif step_type == "infeasible":
            return "Artificial variables remain in the optimal solution with non-zero values. Problem is infeasible."
        
        else:
            return f"Step: {step_type}"
