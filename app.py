import streamlit as st
import numpy as np
import pulp
from solvers.simplex_method import SimplexSolver
from solvers.graphical_method import GraphicalSolver
from solvers.big_m_method import BigMSolver
from utils.input_parser import InputParser
from utils.problem_formatter import ProblemFormatter
from examples.sample_problems import get_sample_problems

def main():
    st.set_page_config(
        page_title="Linear Programming Solver",
        page_icon="📊",
        layout="wide"
    )
    
    st.title("📊 Linear Programming Solver")
    st.markdown("Solve Linear Programming problems with detailed step-by-step solutions using multiple methods")
    
    # Sidebar for navigation
    with st.sidebar:
        st.header("Navigation")
        page = st.radio(
            "Select Page",
            ["Problem Input", "Example Problems", "About Methods"]
        )
    
    if page == "Problem Input":
        show_problem_input()
    elif page == "Example Problems":
        show_example_problems()
    else:
        show_about_methods()

def show_problem_input():
    st.header("Linear Programming Problem Input")
    
    # Problem type selection
    col1, col2 = st.columns(2)
    with col1:
        problem_type = st.selectbox(
            "Problem Type",
            ["Maximize", "Minimize"]
        )
    
    with col2:
        method = st.selectbox(
            "Solution Method",
            ["Simplex Method", "Graphical Method", "Big M Method"]
        )
    
    # Objective function input
    st.subheader("Objective Function")
    st.markdown("Enter coefficients for the objective function (e.g., for 3x₁ + 2x₂, enter '3, 2')")
    
    obj_coeffs = st.text_input(
        "Objective Function Coefficients",
        placeholder="3, 2, 1",
        help="Enter coefficients separated by commas"
    )
    
    # Number of constraints
    num_constraints = st.number_input(
        "Number of Constraints",
        min_value=1,
        max_value=10,
        value=2
    )
    
    # Constraints input
    st.subheader("Constraints")
    constraints = []
    
    for i in range(num_constraints):
        st.markdown(f"**Constraint {i+1}:**")
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            constraint_coeffs = st.text_input(
                f"Coefficients for constraint {i+1}",
                key=f"constraint_{i}_coeffs",
                placeholder="2, 1",
                help="Enter coefficients separated by commas"
            )
        
        with col2:
            constraint_type = st.selectbox(
                "Type",
                ["≤", "≥", "="],
                key=f"constraint_{i}_type"
            )
        
        with col3:
            rhs = st.number_input(
                "RHS",
                key=f"constraint_{i}_rhs",
                value=0.0
            )
        
        if constraint_coeffs:
            constraints.append({
                'coefficients': constraint_coeffs,
                'type': constraint_type,
                'rhs': rhs
            })
    
    # Non-negativity constraints
    st.subheader("Variable Constraints")
    non_negativity = st.checkbox(
        "All variables are non-negative (xᵢ ≥ 0)",
        value=True
    )
    
    # Solve button
    if st.button("Solve Problem", type="primary"):
        if obj_coeffs and len(constraints) > 0:
            solve_problem(problem_type, method, obj_coeffs, constraints, non_negativity)
        else:
            st.error("Please enter the objective function and at least one constraint.")

def solve_problem(problem_type, method, obj_coeffs, constraints, non_negativity):
    try:
        # Parse input
        parser = InputParser()
        parsed_problem = parser.parse_problem(
            problem_type, obj_coeffs, constraints, non_negativity
        )
        
        if parsed_problem['error']:
            st.error(parsed_problem['error'])
            return
        
        # Display formatted problem
        formatter = ProblemFormatter()
        st.subheader("Problem Formulation")
        st.markdown(formatter.format_problem(parsed_problem))
        
        # Solve using selected method
        st.subheader(f"Solution using {method}")
        
        if method == "Simplex Method":
            solver = SimplexSolver()
            result = solver.solve(parsed_problem)
        elif method == "Graphical Method":
            if len(parsed_problem['objective']) > 2:
                st.error("Graphical method only supports problems with 2 variables.")
                return
            solver = GraphicalSolver()
            result = solver.solve(parsed_problem)
        else:  # Big M Method
            solver = BigMSolver()
            result = solver.solve(parsed_problem)
        
        # Display results
        display_solution(result, method)
        
    except Exception as e:
        st.error(f"An error occurred while solving the problem: {str(e)}")

def display_solution(result, method):
    if result['status'] == 'error':
        st.error(result['message'])
        return
    
    # Show step-by-step solution
    if 'steps' in result:
        st.subheader("Step-by-Step Solution")
        for i, step in enumerate(result['steps'], 1):
            with st.expander(f"Step {i}: {step['title']}", expanded=i==1):
                st.markdown(step['explanation'])
                if 'table' in step:
                    st.dataframe(step['table'])
                if 'figure' in step:
                    st.pyplot(step['figure'])
    
    # Show final solution
    st.subheader("Final Solution")
    
    if result['status'] == 'optimal':
        st.success("✅ Optimal solution found!")
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Optimal Values:**")
            for var, value in result['variables'].items():
                st.write(f"{var} = {value:.4f}")
        
        with col2:
            st.markdown("**Objective Value:**")
            st.write(f"Z = {result['objective_value']:.4f}")
    
    elif result['status'] == 'unbounded':
        st.warning("⚠️ The problem is unbounded.")
        st.markdown("The objective function can be increased indefinitely.")
    
    elif result['status'] == 'infeasible':
        st.error("❌ The problem is infeasible.")
        st.markdown("There is no solution that satisfies all constraints.")
    
    else:
        st.info(f"Status: {result['status']}")

def show_example_problems():
    st.header("Example Problems")
    st.markdown("Select from pre-defined problems to understand the solving process:")
    
    examples = get_sample_problems()
    
    selected_example = st.selectbox(
        "Choose an example",
        list(examples.keys())
    )
    
    if selected_example:
        problem = examples[selected_example]
        
        st.subheader(f"Example: {selected_example}")
        st.markdown(problem['description'])
        
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Problem Formulation:**")
            st.code(problem['formulation'], language='text')
        
        with col2:
            st.markdown("**Expected Solution:**")
            st.code(problem['solution'], language='text')
        
        if st.button("Load This Example"):
            # Store example data in session state for use in Problem Input
            st.session_state.example_data = problem['data']
            st.success("Example loaded! Go to 'Problem Input' to solve.")

def show_about_methods():
    st.header("Solution Methods")
    
    methods = {
        "Simplex Method": {
            "description": """
            The Simplex Method is the most widely used algorithm for solving linear programming problems.
            It systematically examines the vertices of the feasible region to find the optimal solution.
            
            **Key Features:**
            - Works for problems with any number of variables
            - Provides complete step-by-step tableaux
            - Shows basis changes and pivot operations
            - Handles both maximization and minimization problems
            
            **When to Use:**
            - Standard form linear programming problems
            - Problems with more than 2 variables
            - When you need detailed algebraic steps
            """,
            "steps": [
                "Convert problem to standard form",
                "Set up initial simplex tableau",
                "Identify entering and leaving variables",
                "Perform pivot operations",
                "Check for optimality",
                "Repeat until optimal solution is found"
            ]
        },
        
        "Graphical Method": {
            "description": """
            The Graphical Method solves linear programming problems by plotting constraints
            and finding the optimal point on the feasible region boundary.
            
            **Key Features:**
            - Visual representation of the problem
            - Easy to understand and interpret
            - Shows feasible region clearly
            - Limited to 2-variable problems
            
            **When to Use:**
            - Problems with exactly 2 decision variables
            - Educational purposes to visualize LP concepts
            - Quick solutions for simple problems
            """,
            "steps": [
                "Plot constraint lines on coordinate system",
                "Identify feasible region",
                "Find corner points of feasible region",
                "Evaluate objective function at each corner point",
                "Select the optimal corner point"
            ]
        },
        
        "Big M Method": {
            "description": """
            The Big M Method is used to solve linear programming problems that are not
            in standard form, particularly those with equality constraints or ≥ constraints.
            
            **Key Features:**
            - Handles mixed constraint types (≤, ≥, =)
            - Uses artificial variables with large penalty coefficients
            - Converts any LP problem to standard form
            - Detects infeasible solutions
            
            **When to Use:**
            - Problems with equality constraints
            - Problems with ≥ constraints
            - Mixed constraint problems
            - When other methods are not directly applicable
            """,
            "steps": [
                "Add slack, surplus, and artificial variables",
                "Assign big M coefficients to artificial variables",
                "Set up modified simplex tableau",
                "Solve using simplex method",
                "Check if artificial variables are in final solution",
                "Interpret results based on artificial variable values"
            ]
        }
    }
    
    for method_name, method_info in methods.items():
        with st.expander(f"{method_name}", expanded=False):
            st.markdown(method_info['description'])
            
            st.markdown("**Solution Steps:**")
            for i, step in enumerate(method_info['steps'], 1):
                st.markdown(f"{i}. {step}")

if __name__ == "__main__":
    main()
