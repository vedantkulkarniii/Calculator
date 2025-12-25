from flask import Flask, render_template, request, jsonify
import re

app = Flask(__name__)

@app.route('/')
def index():
    """Render the calculator interface"""
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    """
    Handle calculation requests from the frontend
    Expected JSON format: {"expression": "mathematical expression"}
    """
    try:
        data = request.get_json()
        expression = data.get('expression', '')
        
        # Validate the expression to prevent security issues
        if not is_valid_expression(expression):
            return jsonify({'error': 'Invalid expression'}), 400
        
        # Perform the calculation
        result = evaluate_expression(expression)
        
        return jsonify({'result': result})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 400

def is_valid_expression(expression):
    """
    Validate that the expression contains only allowed characters
    """
    # Allow digits, operators (+, -, *, /), decimal point, and parentheses
    pattern = r'^[0-9+\-*/().\s]+$'
    return bool(re.match(pattern, expression))

def evaluate_expression(expression):
    """
    Evaluate the mathematical expression safely
    """
    # Replace common symbols with Python operators
    expression = expression.replace('×', '*').replace('÷', '/')
    
    # Check for division by zero
    if '/0' in expression.replace(' ', ''):
        raise ValueError("Division by zero")
    
    # Evaluate the expression
    try:
        # Use eval with a restricted namespace to prevent code injection
        allowed_names = {
            "__builtins__": {},
            "abs": abs,
            "round": round,
        }
        result = eval(expression, allowed_names)
        
        # Format result to avoid floating point precision issues
        if isinstance(result, float):
            # Round to 10 decimal places to handle floating point errors
            result = round(result, 10)
            # Convert to int if it's a whole number
            if result.is_integer():
                result = int(result)
        
        return result
    except ZeroDivisionError:
        raise ValueError("Division by zero")
    except:
        raise ValueError("Invalid expression")

if __name__ == '__main__':
    app.run(debug=True)