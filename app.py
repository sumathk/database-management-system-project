from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from database import create_connection

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Home page
@app.route('/')
def index():
    connection = create_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        
        # Get stats
        cursor.execute("SELECT COUNT(*) as count FROM customers")
        customer_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM vehicles")
        vehicle_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM repair_orders WHERE status != 'completed'")
        active_repairs = cursor.fetchone()['count']
        
        cursor.execute("""
            SELECT ro.*, v.make, v.model, v.license_plate, c.name as customer_name 
            FROM repair_orders ro 
            JOIN vehicles v ON ro.vehicle_id = v.id 
            JOIN customers c ON v.customer_id = c.id 
            WHERE ro.status != 'completed' 
            ORDER BY ro.created_at DESC 
            LIMIT 5
        """)
        recent_repairs = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return render_template('index.html', 
                             customer_count=customer_count,
                             vehicle_count=vehicle_count,
                             active_repairs=active_repairs,
                             recent_repairs=recent_repairs)
    return "Database connection failed"

# Customers management
@app.route('/customers')
def customers():
    connection = create_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM customers ORDER BY name")
        customers = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('customers.html', customers=customers)
    return "Database connection failed"

@app.route('/add_customer', methods=['POST'])
def add_customer():
    name = request.form['name']
    phone = request.form['phone']
    email = request.form['email']
    address = request.form['address']
    
    connection = create_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO customers (name, phone, email, address) VALUES (%s, %s, %s, %s)",
            (name, phone, email, address)
        )
        connection.commit()
        cursor.close()
        connection.close()
        flash('Customer added successfully!', 'success')
    return redirect(url_for('customers'))

# Vehicles management
@app.route('/vehicles')
def vehicles():
    connection = create_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT v.*, c.name as customer_name 
            FROM vehicles v 
            JOIN customers c ON v.customer_id = c.id 
            ORDER BY v.make, v.model
        """)
        vehicles = cursor.fetchall()
        
        cursor.execute("SELECT id, name FROM customers")
        customers = cursor.fetchall()
        
        cursor.close()
        connection.close()
        return render_template('vehicles.html', vehicles=vehicles, customers=customers)
    return "Database connection failed"

@app.route('/add_vehicle', methods=['POST'])
def add_vehicle():
    customer_id = request.form['customer_id']
    make = request.form['make']
    model = request.form['model']
    year = request.form['year']
    vin = request.form['vin']
    license_plate = request.form['license_plate']
    
    connection = create_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO vehicles (customer_id, make, model, year, vin, license_plate) VALUES (%s, %s, %s, %s, %s, %s)",
            (customer_id, make, model, year, vin, license_plate)
        )
        connection.commit()
        cursor.close()
        connection.close()
        flash('Vehicle added successfully!', 'success')
    return redirect(url_for('vehicles'))

# Repair orders management
@app.route('/repairs')
def repairs():
    connection = create_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("""
            SELECT ro.*, v.make, v.model, v.license_plate, c.name as customer_name 
            FROM repair_orders ro 
            JOIN vehicles v ON ro.vehicle_id = v.id 
            JOIN customers c ON v.customer_id = c.id 
            ORDER BY ro.created_at DESC
        """)
        repairs = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('repairs.html', repairs=repairs)
    return "Database connection failed"

@app.route('/add_repair')
def add_repair_form():
    connection = create_connection()
    if connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, make, model, license_plate FROM vehicles")
        vehicles = cursor.fetchall()
        cursor.close()
        connection.close()
        return render_template('add_repair.html', vehicles=vehicles)
    return "Database connection failed"

@app.route('/add_repair', methods=['POST'])
def add_repair():
    vehicle_id = request.form['vehicle_id']
    description = request.form['description']
    estimated_cost = request.form['estimated_cost'] or None
    
    connection = create_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO repair_orders (vehicle_id, description, estimated_cost) VALUES (%s, %s, %s)",
            (vehicle_id, description, estimated_cost)
        )
        connection.commit()
        cursor.close()
        connection.close()
        flash('Repair order added successfully!', 'success')
    return redirect(url_for('repairs'))

@app.route('/update_repair_status/<int:repair_id>', methods=['POST'])
def update_repair_status(repair_id):
    status = request.form['status']
    actual_cost = request.form.get('actual_cost') or None
    
    connection = create_connection()
    if connection:
        cursor = connection.cursor()
        if status == 'completed' and actual_cost:
            cursor.execute(
                "UPDATE repair_orders SET status = %s, actual_cost = %s, completed_at = NOW() WHERE id = %s",
                (status, actual_cost, repair_id)
            )
        else:
            cursor.execute(
                "UPDATE repair_orders SET status = %s WHERE id = %s",
                (status, repair_id)
            )
        connection.commit()
        cursor.close()
        connection.close()
        flash('Repair status updated successfully!', 'success')
    return redirect(url_for('repairs'))

if __name__ == '__main__':
    app.run(debug=True)