import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from typing import Dict, List, Any, Tuple
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend

class GraphicalSolver:
    def __init__(self):
        self.steps = []
        
    def solve(self, problem: Dict[str, Any]) -> Dict[str, Any]:
        """Solve 2-variable LP problem using Graphical Method"""
        try:
            if len(problem['objective']) != 2:
                return {
                    'status': 'error',
                    'message': 'Graphical method only supports 2-variable problems.'
                }
            
            self.steps = []
            
            # Step 1: Plot constraints and find feasible region
            fig, feasible_points = self._plot_constraints_and_feasible_region(problem)
            
            self._add_step(
                "Plot Constraints and Feasible Region",
                "Plot all constraint lines and identify the feasible region (shaded area).",
                figure=fig
            )
            
            if not feasible_points:
                return {
                    'status': 'infeasible',
                    'message': 'No feasible region exists.',
                    'steps': self.steps
                }
            
            # Step 2: Find corner points
            corner_points = self._find_corner_points(problem, feasible_points)
            
            # Step 3: Evaluate objective function at corner points
            evaluations = []
            for point in corner_points:
                value = sum(problem['objective'][i] * point[i] for i in range(2))
                evaluations.append((point, value))
            
            # Create evaluation table
            eval_text = "Corner Point Evaluations:\n\n"
            for point, value in evaluations:
                eval_text += f"({point[0]:.3f}, {point[1]:.3f}): Z = {problem['objective'][0]}×{point[0]:.3f} + {problem['objective'][1]}×{point[1]:.3f} = {value:.3f}\n"
            
            self._add_step(
                "Evaluate Objective Function at Corner Points",
                eval_text
            )
            
            # Step 4: Find optimal solution
            if problem['type'] == 'maximize':
                optimal_point, optimal_value = max(evaluations, key=lambda x: x[1])
            else:
                optimal_point, optimal_value = min(evaluations, key=lambda x: x[1])
            
            # Step 5: Plot optimal solution
            fig_optimal = self._plot_optimal_solution(problem, feasible_points, corner_points, optimal_point)
            
            self._add_step(
                "Optimal Solution",
                f"The optimal point is ({optimal_point[0]:.3f}, {optimal_point[1]:.3f}) with objective value {optimal_value:.3f}",
                figure=fig_optimal
            )
            
            return {
                'status': 'optimal',
                'variables': {'x1': optimal_point[0], 'x2': optimal_point[1]},
                'objective_value': optimal_value,
                'steps': self.steps
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f"Error in graphical method: {str(e)}"
            }
    
    def _plot_constraints_and_feasible_region(self, problem: Dict[str, Any]) -> Tuple[plt.Figure, List[Tuple[float, float]]]:
        """Plot constraints and identify feasible region"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Set up the plotting range
        x_max, y_max = 20, 20  # Default range
        
        # Plot constraints
        constraint_lines = []
        
        for i, constraint in enumerate(problem['constraints']):
            a, b = constraint[0], constraint[1]
            rhs = problem['rhs'][i]
            constraint_type = problem['constraint_types'][i]
            
            if b != 0:
                # Line: ax + by = rhs => y = (rhs - ax) / b
                x_vals = np.linspace(-1, x_max + 5, 100)
                y_vals = [(rhs - a * x) / b for x in x_vals]
                
                # Plot the line
                ax.plot(x_vals, y_vals, label=f'Constraint {i+1}: {a}x₁ + {b}x₂ {constraint_type} {rhs}')
                constraint_lines.append((a, b, rhs, constraint_type))
                
                # Determine which side to shade based on constraint type
                if constraint_type == '<=':
                    ax.fill_between(x_vals, y_vals, y_max + 5, alpha=0.1, color=f'C{i}')
                elif constraint_type == '>=':
                    ax.fill_between(x_vals, y_vals, -5, alpha=0.1, color=f'C{i}')
            
            elif a != 0:
                # Vertical line: ax = rhs => x = rhs/a
                x_val = rhs / a
                ax.axvline(x=x_val, label=f'Constraint {i+1}: {a}x₁ {constraint_type} {rhs}')
                
                if constraint_type == '<=':
                    ax.axvspan(-5, x_val, alpha=0.1, color=f'C{i}')
                elif constraint_type == '>=':
                    ax.axvspan(x_val, x_max + 5, alpha=0.1, color=f'C{i}')
        
        # Add non-negativity constraints if applicable
        if problem.get('non_negativity', True):
            ax.axhline(y=0, color='black', linewidth=0.8, label='x₂ ≥ 0')
            ax.axvline(x=0, color='black', linewidth=0.8, label='x₁ ≥ 0')
        
        # Find feasible region by checking intersection points
        feasible_points = self._find_feasible_region_points(problem)
        
        if feasible_points:
            # Plot feasible region
            hull_points = self._compute_convex_hull(feasible_points)
            if len(hull_points) >= 3:
                polygon = Polygon(hull_points, alpha=0.3, color='green', label='Feasible Region')
                ax.add_patch(polygon)
        
        ax.set_xlim(-1, x_max)
        ax.set_ylim(-1, y_max)
        ax.set_xlabel('x₁')
        ax.set_ylabel('x₂')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.set_title('Linear Programming Problem - Constraints and Feasible Region')
        
        plt.tight_layout()
        return fig, feasible_points
    
    def _find_feasible_region_points(self, problem: Dict[str, Any]) -> List[Tuple[float, float]]:
        """Find points that form the feasible region"""
        # Generate a grid of test points
        x_range = np.linspace(0, 20, 50)
        y_range = np.linspace(0, 20, 50)
        
        feasible_points = []
        
        for x in x_range:
            for y in y_range:
                if self._is_feasible_point(x, y, problem):
                    feasible_points.append((x, y))
        
        # Also check intersection points of constraints
        intersection_points = self._find_constraint_intersections(problem)
        for point in intersection_points:
            if self._is_feasible_point(point[0], point[1], problem):
                feasible_points.append(point)
        
        return feasible_points
    
    def _find_constraint_intersections(self, problem: Dict[str, Any]) -> List[Tuple[float, float]]:
        """Find intersection points of constraint lines"""
        intersections = []
        constraints = problem['constraints']
        rhs = problem['rhs']
        
        # Intersection with axes (if non-negativity constraints exist)
        if problem.get('non_negativity', True):
            for i, constraint in enumerate(constraints):
                a, b = constraint[0], constraint[1]
                rhs_val = rhs[i]
                
                # Intersection with x-axis (y=0)
                if a != 0:
                    x_intercept = rhs_val / a
                    if x_intercept >= 0:
                        intersections.append((x_intercept, 0))
                
                # Intersection with y-axis (x=0)
                if b != 0:
                    y_intercept = rhs_val / b
                    if y_intercept >= 0:
                        intersections.append((0, y_intercept))
        
        # Intersections between constraint lines
        for i in range(len(constraints)):
            for j in range(i + 1, len(constraints)):
                intersection = self._line_intersection(
                    constraints[i], rhs[i],
                    constraints[j], rhs[j]
                )
                if intersection:
                    intersections.append(intersection)
        
        return intersections
    
    def _line_intersection(self, line1: List[float], rhs1: float, 
                          line2: List[float], rhs2: float) -> Tuple[float, float]:
        """Find intersection of two lines"""
        a1, b1 = line1[0], line1[1]
        a2, b2 = line2[0], line2[1]
        
        # Solve system: a1*x + b1*y = rhs1, a2*x + b2*y = rhs2
        det = a1 * b2 - a2 * b1
        
        if abs(det) < 1e-10:  # Lines are parallel
            return None
        
        x = (rhs1 * b2 - rhs2 * b1) / det
        y = (a1 * rhs2 - a2 * rhs1) / det
        
        return (x, y)
    
    def _is_feasible_point(self, x: float, y: float, problem: Dict[str, Any]) -> bool:
        """Check if a point satisfies all constraints"""
        point = [x, y]
        
        # Check non-negativity
        if problem.get('non_negativity', True):
            if x < 0 or y < 0:
                return False
        
        # Check all constraints
        for i, constraint in enumerate(problem['constraints']):
            lhs = sum(constraint[j] * point[j] for j in range(2))
            rhs_val = problem['rhs'][i]
            constraint_type = problem['constraint_types'][i]
            
            if constraint_type == '<=':
                if lhs > rhs_val + 1e-10:
                    return False
            elif constraint_type == '>=':
                if lhs < rhs_val - 1e-10:
                    return False
            elif constraint_type == '=':
                if abs(lhs - rhs_val) > 1e-10:
                    return False
        
        return True
    
    def _find_corner_points(self, problem: Dict[str, Any], feasible_points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Find corner points of the feasible region"""
        if not feasible_points:
            return []
        
        # Use convex hull to find corner points
        return self._compute_convex_hull(feasible_points)
    
    def _compute_convex_hull(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Compute convex hull using Graham scan algorithm"""
        if len(points) < 3:
            return points
        
        def cross_product(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        
        # Remove duplicates
        points = list(set(points))
        points.sort()
        
        if len(points) <= 1:
            return points
        
        # Build lower hull
        lower = []
        for p in points:
            while len(lower) >= 2 and cross_product(lower[-2], lower[-1], p) <= 0:
                lower.pop()
            lower.append(p)
        
        # Build upper hull
        upper = []
        for p in reversed(points):
            while len(upper) >= 2 and cross_product(upper[-2], upper[-1], p) <= 0:
                upper.pop()
            upper.append(p)
        
        return lower[:-1] + upper[:-1]
    
    def _plot_optimal_solution(self, problem: Dict[str, Any], feasible_points: List[Tuple[float, float]], 
                              corner_points: List[Tuple[float, float]], optimal_point: Tuple[float, float]) -> plt.Figure:
        """Plot the optimal solution"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # Plot constraints (simplified)
        x_max, y_max = 20, 20
        
        for i, constraint in enumerate(problem['constraints']):
            a, b = constraint[0], constraint[1]
            rhs = problem['rhs'][i]
            constraint_type = problem['constraint_types'][i]
            
            if b != 0:
                x_vals = np.linspace(-1, x_max + 5, 100)
                y_vals = [(rhs - a * x) / b for x in x_vals]
                ax.plot(x_vals, y_vals, label=f'Constraint {i+1}', alpha=0.7)
        
        # Plot feasible region
        if len(corner_points) >= 3:
            polygon = Polygon(corner_points, alpha=0.3, color='lightblue', label='Feasible Region')
            ax.add_patch(polygon)
        
        # Plot corner points
        for i, point in enumerate(corner_points):
            ax.plot(point[0], point[1], 'ro', markersize=8)
            ax.annotate(f'({point[0]:.2f}, {point[1]:.2f})', 
                       (point[0], point[1]), xytext=(5, 5), textcoords='offset points')
        
        # Highlight optimal point
        ax.plot(optimal_point[0], optimal_point[1], 'go', markersize=12, label=f'Optimal Point')
        ax.annotate(f'Optimal: ({optimal_point[0]:.3f}, {optimal_point[1]:.3f})', 
                   (optimal_point[0], optimal_point[1]), xytext=(10, 10), 
                   textcoords='offset points', fontweight='bold', color='green')
        
        # Plot objective function direction
        obj_x, obj_y = problem['objective'][0], problem['objective'][1]
        ax.arrow(optimal_point[0], optimal_point[1], obj_x, obj_y, 
                head_width=0.5, head_length=0.3, fc='red', ec='red', 
                label='Objective Direction')
        
        ax.set_xlim(-1, x_max)
        ax.set_ylim(-1, y_max)
        ax.set_xlabel('x₁')
        ax.set_ylabel('x₂')
        ax.grid(True, alpha=0.3)
        ax.legend()
        ax.set_title('Optimal Solution')
        
        plt.tight_layout()
        return fig
    
    def _add_step(self, title: str, explanation: str, figure: plt.Figure = None):
        """Add a step to the solution process"""
        step = {
            'title': title,
            'explanation': explanation
        }
        if figure:
            step['figure'] = figure
        self.steps.append(step)
