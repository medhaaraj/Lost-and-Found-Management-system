from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_mysqldb import MySQL
from functools import wraps
import MySQLdb.cursors
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_in_production'

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Srkhan5878!'
app.config['MYSQL_DB'] = 'lost'

mysql = MySQL(app)

# Decorator for admin authentication
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please login as admin first', 'danger')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# Decorator for student authentication
def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'student_id' not in session:
            flash('Please login as student first', 'danger')
            return redirect(url_for('student_login'))
        return f(*args, **kwargs)
    return decorated_function

# Home Page
@app.route('/')
def index():
    return render_template('index.html')

# Student Routes
@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email = request.form['email']
        phone = request.form['phone']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM Student WHERE email = %s AND phone = %s', (email, phone))
        student = cursor.fetchone()
        
        if student:
            session['student_id'] = student['student_id']
            session['student_name'] = student['name']
            flash('Login successful!', 'success')
            return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    
    return render_template('student_login.html')

@app.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        
        cursor = mysql.connection.cursor()
        try:
            cursor.execute('INSERT INTO Student (name, email, phone) VALUES (%s, %s, %s)', 
                         (name, email, phone))
            mysql.connection.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('student_login'))
        except:
            flash('Email or phone already exists', 'danger')
        finally:
            cursor.close()
    
    return render_template('student_register.html')

@app.route('/student/dashboard')
@student_required
def student_dashboard():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    # Get student history using procedure
    cursor.callproc('GetStudentHistory', [session['student_id']])
    history = cursor.fetchall()
    cursor.nextset()
    
    cursor.close()
    return render_template('student_dashboard.html', history=history)

@app.route('/student/report-lost', methods=['GET', 'POST'])
@student_required
def report_lost():
    if request.method == 'POST':
        item_name = request.form['item_name']
        description = request.form['description']
        category = request.form['category']
        location = request.form['location']
        date_lost = request.form['date_lost']
        
        cursor = mysql.connection.cursor()
        try:
            # Insert item first
            cursor.execute('''INSERT INTO Item (item_name, description, category, date_reported) 
                            VALUES (%s, %s, %s, CURDATE())''', 
                         (item_name, description, category))
            item_id = cursor.lastrowid
            
            # Insert lost report
            cursor.execute('''INSERT INTO LostReport (student_id, item_id, location, date_lost) 
                            VALUES (%s, %s, %s, %s)''', 
                         (session['student_id'], item_id, location, date_lost))
            mysql.connection.commit()
            flash('Lost item reported successfully!', 'success')
            return redirect(url_for('student_dashboard'))
        except Exception as e:
            flash(f'Error reporting item: {str(e)}', 'danger')
        finally:
            cursor.close()
    
    return render_template('report_lost.html')

@app.route('/student/report-found', methods=['GET', 'POST'])
@student_required
def report_found():
    if request.method == 'POST':
        item_name = request.form['item_name']
        description = request.form['description']
        category = request.form['category']
        location = request.form['location']
        date_found = request.form['date_found']
        
        cursor = mysql.connection.cursor()
        try:
            # Insert item first
            cursor.execute('''INSERT INTO Item (item_name, description, category, date_reported) 
                            VALUES (%s, %s, %s, CURDATE())''', 
                         (item_name, description, category))
            item_id = cursor.lastrowid
            
            # Insert found report
            cursor.execute('''INSERT INTO FoundReport (student_id, item_id, location, date_found) 
                            VALUES (%s, %s, %s, %s)''', 
                         (session['student_id'], item_id, location, date_found))
            mysql.connection.commit()
            flash('Found item reported successfully!', 'success')
            return redirect(url_for('student_dashboard'))
        except Exception as e:
            flash(f'Error reporting item: {str(e)}', 'danger')
        finally:
            cursor.close()
    
    return render_template('report_found.html')

@app.route('/student/browse-found')
@student_required
def browse_found():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''SELECT f.found_id, i.item_name, i.description, i.category, 
                      f.location, f.date_found, s.name as finder_name
                      FROM FoundReport f
                      JOIN Item i ON f.item_id = i.item_id
                      JOIN Student s ON f.student_id = s.student_id
                      ORDER BY f.date_found DESC''')
    found_items = cursor.fetchall()
    cursor.close()
    return render_template('browse_found.html', items=found_items)

@app.route('/student/claim/<int:found_id>', methods=['POST'])
@student_required
def make_claim(found_id):
    cursor = mysql.connection.cursor()
    try:
        cursor.execute('''INSERT INTO Claim (found_id, student_id, claim_status, claim_date) 
                        VALUES (%s, %s, 'Pending', CURDATE())''', 
                     (found_id, session['student_id']))
        mysql.connection.commit()
        flash('Claim submitted successfully!', 'success')
    except Exception as e:
        flash(f'Error submitting claim: {str(e)}', 'danger')
    finally:
        cursor.close()
    return redirect(url_for('browse_found'))

@app.route('/student/my-claims')
@student_required
def my_claims():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''SELECT c.claim_id, c.claim_status, c.claim_date, 
                      i.item_name, i.description, f.location
                      FROM Claim c
                      JOIN FoundReport f ON c.found_id = f.found_id
                      JOIN Item i ON f.item_id = i.item_id
                      WHERE c.student_id = %s
                      ORDER BY c.claim_date DESC''', [session['student_id']])
    claims = cursor.fetchall()
    cursor.close()
    return render_template('my_claims.html', claims=claims)

# Admin Routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cursor.execute('SELECT * FROM Admin WHERE email = %s AND password = %s', (email, password))
        admin = cursor.fetchone()
        
        if admin:
            session['admin_id'] = admin['admin_id']
            session['admin_name'] = admin['name']
            flash('Admin login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    # Get admin summary using procedure
    cursor.callproc('AdminSummary')
    summary = cursor.fetchone()
    cursor.nextset()
    
    cursor.close()
    return render_template('admin_dashboard.html', summary=summary)

@app.route('/admin/pending-claims')
@admin_required
def pending_claims():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.execute('''SELECT c.claim_id, c.claim_date, c.claim_status,
                      s.name as claimant_name, s.email, s.phone,
                      i.item_name, i.description, i.category,
                      f.location, f.date_found
                      FROM Claim c
                      JOIN Student s ON c.student_id = s.student_id
                      JOIN FoundReport f ON c.found_id = f.found_id
                      JOIN Item i ON f.item_id = i.item_id
                      WHERE c.claim_status = 'Pending'
                      ORDER BY c.claim_date DESC''')
    claims = cursor.fetchall()
    cursor.close()
    return render_template('pending_claims.html', claims=claims)

@app.route('/admin/approve-claim/<int:claim_id>', methods=['POST'])
@admin_required
def approve_claim(claim_id):
    cursor = mysql.connection.cursor()
    try:
        cursor.callproc('ApproveClaim', [claim_id, session['admin_id']])
        mysql.connection.commit()
        flash('Claim approved successfully!', 'success')
    except Exception as e:
        flash(f'Error approving claim: {str(e)}', 'danger')
    finally:
        cursor.close()
    return redirect(url_for('pending_claims'))

@app.route('/admin/reject-claim/<int:claim_id>', methods=['POST'])
@admin_required
def reject_claim(claim_id):
    cursor = mysql.connection.cursor()
    try:
        cursor.callproc('RejectClaim', [claim_id, session['admin_id']])
        mysql.connection.commit()
        flash('Claim rejected successfully!', 'success')
    except Exception as e:
        flash(f'Error rejecting claim: {str(e)}', 'danger')
    finally:
        cursor.close()
    return redirect(url_for('pending_claims'))

@app.route('/admin/match-items')
@admin_required
def match_items():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cursor.callproc('MatchLostAndFound')
    matches = cursor.fetchall()
    cursor.nextset()
    cursor.close()
    return render_template('match_items.html', matches=matches)

@app.route('/admin/all-reports')
@admin_required
def all_reports():
    cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    
    # Get all lost reports
    cursor.execute('''SELECT l.lost_id, i.item_name, i.category, l.location, 
                      l.date_lost, s.name as reporter_name
                      FROM LostReport l
                      JOIN Item i ON l.item_id = i.item_id
                      JOIN Student s ON l.student_id = s.student_id
                      ORDER BY l.date_lost DESC''')
    lost_reports = cursor.fetchall()
    
    # Get all found reports
    cursor.execute('''SELECT f.found_id, i.item_name, i.category, f.location, 
                      f.date_found, s.name as finder_name
                      FROM FoundReport f
                      JOIN Item i ON f.item_id = i.item_id
                      JOIN Student s ON f.student_id = s.student_id
                      ORDER BY f.date_found DESC''')
    found_reports = cursor.fetchall()
    
    cursor.close()
    return render_template('all_reports.html', lost_reports=lost_reports, found_reports=found_reports)

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)