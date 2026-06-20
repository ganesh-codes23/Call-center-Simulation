import os
import time
import datetime
import random
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'call_centre_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///call_center.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
AVATAR_STICKERS = [
    {'value': 'sticker-blue', 'label': 'Ocean Glow'},
    {'value': 'sticker-green', 'label': 'Mint Pulse'},
    {'value': 'sticker-purple', 'label': 'Violet Spark'},
    {'value': 'sticker-sunset', 'label': 'Sunset Shine'}
]

db = SQLAlchemy(app)

# --- Database Models ---
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'employee' or 'lead'
    lead_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    profile_pic = db.Column(db.String(200), nullable=True)  # filename of profile picture
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    calls = db.relationship('Call', backref='user', lazy=True)

class Call(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    scenario = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    wait_time = db.Column(db.Integer, default=0)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    assigned_to_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    assigned_by_lead_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    month_goal = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, completed, overdue
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    assigned_user = db.relationship('User', foreign_keys=[assigned_to_user_id], backref='assigned_tasks')
    lead_user = db.relationship('User', foreign_keys=[assigned_by_lead_id], backref='assigned_task_list')

# --- Logic Bridge (Python + C Simulation) ---
# We write the C logic here as a fallback in case the DLL isn't compiled.
# If logic.c is compiled to logic.dll, we'd use ctypes to load it.

def calculate_perf_c(answered, total):
    # Simulated C logic core
    if total == 0: return 100.0
    return round((answered / total) * 100.0, 2)

def get_employee_status_c(answered, total):
    # Simulated C logic core (75% threshold system)
    if total < 5: return "Probation"
    perf = calculate_perf_c(answered, total)
    return "Permanent" if perf >= 75.0 else "Terminated"

def get_scenario_c():
    scenarios = [
        "Client asks why their transaction failed during payment.",
        "Client reports repeated connection drops during service use.",
        "Client wants guidance on fixing a washing machine error code.",
        "Customer is inquiring about the premium subscription upgrade.",
        "User forgot their account password and needs an immediate reset.",
        "Client is very happy with the service and wants to leave a compliment!",
        "Customer complains about a delayed shipment and demands a refund.",
        "User is having trouble navigating the new mobile app interface.",
        "Client wants to know the operating hours of the physical stores.",
        "Customer reports that they received the wrong item in their delivery.",
        "User is asking for a discount code they saw on social media.",
        "Client needs technical support setting up their new smart TV.",
        "Customer is calling to cancel their ongoing automatic subscription.",
        "User suspects their account was hacked and wants a security freeze.",
        "Client wants a step-by-step walkthrough of the onboarding process."
    ]
    return random.choice(scenarios)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def calculate_company_profit():
    resolved = Call.query.filter_by(status='Resolved').count()
    failed = Call.query.filter_by(status='Failed').count()
    escalated = Call.query.filter_by(status='Escalated').count()
    pending = Call.query.filter_by(status='Pending').count()
    base = resolved * 120 - failed * 40 - escalated * 60
    return max(base, 0)

@app.context_processor
def inject_global():
    profit = 0
    try:
        profit = calculate_company_profit()
    except Exception:
        profit = 0
    return {'company_profit': f"${profit:,}"}

# --- Routes ---

@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    leads = User.query.filter_by(role='lead').all()
    return render_template('login.html', leads=leads)

@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role')
    lead_username = request.form.get('lead_username')
    
    if not username or not password:
        return redirect(url_for('index'))
    
    user = User.query.filter_by(username=username).first()
    if not user:
        # Create new user
        user = User(username=username, password=password, role=role)
        if role == 'employee':
            lead = None
            if lead_username:
                lead = User.query.filter_by(username=lead_username, role='lead').first()
            if not lead:
                lead = User.query.filter_by(username='admin', role='lead').first()
            if not lead:
                lead = User(username='admin', password='admin', role='lead')
                db.session.add(lead)
                db.session.commit()
            user.lead_id = lead.id
        db.session.add(user)
        db.session.commit()
    else:
        # Check password
        if user.password != password:
            return redirect(url_for('index'))  # Invalid password
        if user.role == 'employee' and not user.lead_id:
            lead = None
            if lead_username:
                lead = User.query.filter_by(username=lead_username, role='lead').first()
            if not lead:
                lead = User.query.filter_by(username='admin', role='lead').first()
            if not lead:
                lead = User(username='admin', password='admin', role='lead')
                db.session.add(lead)
                db.session.commit()
            user.lead_id = lead.id
            db.session.commit()
    
    session['user_id'] = user.id
    session['user'] = user.username
    session['role'] = user.role
    session.setdefault('inbox', [])
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    
    if user.role == 'lead':
        # Send routine management message to team leads
        session.setdefault('inbox', [])
        if not any(m.get('type') == 'monthly_target' for m in session['inbox']):
            session['inbox'].append({
                'from': 'Operations Management',
                'msg': "Monthly Target Reminder: We have an aggressive quota to hit this month. Please carefully review your assigned team members' metrics and coach them to deliver exceptional output on their simulations.",
                'type': 'monthly_target',
                'time': datetime.datetime.now().strftime("%H:%M:%S")
            })
            session.modified = True
            
        employees = User.query.filter_by(lead_id=user.id).all()
        team_data = []
        for emp in employees:
            calls = Call.query.filter_by(user_id=emp.id).all()
            total = len(calls)
            answered = len([c for c in calls if c.status == 'Resolved'])
            percentage = calculate_perf_c(answered, total)
            status = get_employee_status_c(answered, total)
            team_data.append({
                'id': emp.id,
                'username': emp.username,
                'total_calls': total,
                'percentage': percentage,
                'status': status
            })
        return render_template('dashboard.html', 
                              is_lead=True,
                              team_data=team_data,
                              user=user,
                              inbox_count=len(session.get('inbox', [])))

    calls = Call.query.filter_by(user_id=user.id).order_by(Call.timestamp.desc()).all()
    total = len(calls)
    answered = len([c for c in calls if c.status == 'Resolved'])
    percentage = calculate_perf_c(answered, total)
    status = get_employee_status_c(answered, total)
    
    # Ensure inbox exists before appending notifications
    session.setdefault('inbox', [])
    # Check for Congratulatory Message trigger
    if status == "Permanent" and not any(m['type'] == 'congrats' for m in session['inbox']):
        session['inbox'].append({
            'from': 'Team Lead',
            'msg': f"Congratulations {user.username}! You have secured your Permanent ID with a {percentage}% score.",
            'type': 'congrats',
            'time': datetime.datetime.now().strftime("%H:%M:%S")
        })
        session.modified = True

    return render_template('dashboard.html', 
                          percentage=percentage, 
                          status=status, 
                          calls=calls,
                          is_lead=False,
                          user=user,
                          inbox_count=len(session.get('inbox', [])))

@app.route('/history')
def history():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    calls = Call.query.filter_by(user_id=user.id).order_by(Call.timestamp.desc()).all()
    
    return render_template('history.html', calls=calls, username=user.username)

@app.route('/team')
def team():
    if 'user_id' not in session or session.get('role') != 'lead':
        return redirect(url_for('index'))
    
    lead = User.query.get(session['user_id'])
    employees = User.query.filter_by(lead_id=lead.id).all()
    
    team_data = []
    for emp in employees:
        calls = Call.query.filter_by(user_id=emp.id).all()
        total = len(calls)
        answered = len([c for c in calls if c.status == 'Resolved'])
        percentage = calculate_perf_c(answered, total)
        status = get_employee_status_c(answered, total)
        tasks = Task.query.filter_by(assigned_to_user_id=emp.id).all()
        completed_tasks = len([t for t in tasks if t.status == 'completed'])
        team_data.append({
            'id': emp.id,
            'username': emp.username,
            'total_calls': total,
            'percentage': percentage,
            'status': status,
            'total_tasks': len(tasks),
            'completed_tasks': completed_tasks
        })
    
    if not team_data:
        unassigned_emps = User.query.filter_by(role='employee', lead_id=None).all()
        for emp in unassigned_emps:
            calls = Call.query.filter_by(user_id=emp.id).all()
            total = len(calls)
            answered = len([c for c in calls if c.status == 'Resolved'])
            percentage = calculate_perf_c(answered, total)
            status = get_employee_status_c(answered, total)
            tasks = Task.query.filter_by(assigned_to_user_id=emp.id).all()
            completed_tasks = len([t for t in tasks if t.status == 'completed'])
            team_data.append({
                'id': emp.id,
                'username': emp.username,
                'total_calls': total,
                'percentage': percentage,
                'status': status,
                'total_tasks': len(tasks),
                'completed_tasks': completed_tasks
            })
    
    return render_template('team.html', team_data=team_data)

@app.route('/start_call', methods=['GET', 'POST'])
def start_call():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    now = time.time()
    last_call = session.get('last_call_timestamp')
    wait_time = 0
    if last_call:
        wait_time = int(now - last_call)
    
    scenario = get_scenario_c()
    
    # Store call details in session for user to respond
    session['pending_call'] = {
        'scenario': scenario,
        'wait_time': wait_time,
        'timestamp': now
    }
    session['last_call_timestamp'] = now
    
    return redirect(url_for('handle_call'))

@app.route('/handle_call', methods=['GET', 'POST'])
def handle_call():
    if 'user_id' not in session or 'pending_call' not in session:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        try:
            result = request.form.get('result')
            answered = result == 'Resolved'  # Only resolved counts as answered
            
            user = User.query.get(session['user_id'])
            pending = session['pending_call']
            
            call = Call(
                user_id=user.id,
                scenario=pending['scenario'],
                status=result,
                wait_time=pending['wait_time']
            )
            db.session.add(call)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            print(f"Error saving call: {e}")
            return redirect(url_for('dashboard'))
        
        # Update session counters (optional, since we can query)
        if 'total_calls' not in session:
            session['total_calls'] = 0
            session['answered_calls'] = 0
        session['total_calls'] += 1
        if answered:
            session['answered_calls'] += 1
        
        del session['pending_call']
        
        # Continuous flow: automatically generate the next call
        return redirect(url_for('start_call'))
    
    current_time = datetime.datetime.now().strftime("%H:%M:%S")
    return render_template('handle_call.html', scenario=session['pending_call']['scenario'], current_time=current_time)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('index'))

    user = User.query.get(session['user_id'])
    if not user:
        return redirect(url_for('logout'))

    if request.method == 'POST':
        new_username = request.form.get('username')
        if new_username:
            user.username = new_username
            session['user'] = new_username

        profile_file = request.files.get('profile_pic')
        sticker_choice = request.form.get('sticker_choice')

        if profile_file and profile_file.filename and allowed_file(profile_file.filename):
            filename = secure_filename(profile_file.filename)
            filename = f"user_{user.id}_{int(time.time())}_{filename}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            profile_file.save(save_path)
            user.profile_pic = f"uploads/{filename}"
        elif sticker_choice and sticker_choice in [s['value'] for s in AVATAR_STICKERS]:
            user.profile_pic = sticker_choice

        session['age'] = request.form.get('age')
        session['dob'] = request.form.get('dob')
        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template(
        'profile.html',
        user=user,
        age=session.get('age', ''),
        dob=session.get('dob', ''),
        stickers=AVATAR_STICKERS
    )

@app.route('/assign_task/<int:emp_id>', methods=['GET', 'POST'])
def assign_task(emp_id):
    if 'user_id' not in session or session.get('role') != 'lead':
        return redirect(url_for('index'))
    
    lead = User.query.get(session['user_id'])
    employee = User.query.get(emp_id)
    
    if not employee or employee.lead_id != lead.id:
        return redirect(url_for('team'))
    
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        month_goal = request.form.get('month_goal')
        due_date_str = request.form.get('due_date')
        
        due_date = None
        if due_date_str:
            try:
                due_date = datetime.datetime.strptime(due_date_str, '%Y-%m-%d')
            except:
                pass
        
        task = Task(
            assigned_to_user_id=emp_id,
            assigned_by_lead_id=lead.id,
            title=title,
            description=description,
            month_goal=month_goal,
            due_date=due_date,
            status='pending'
        )
        db.session.add(task)
        db.session.commit()
        return redirect(url_for('team'))
    
    return render_template('assign_task.html', employee=employee)

@app.route('/inbox')
def inbox():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    
    # Get assigned tasks for this user
    tasks = Task.query.filter_by(assigned_to_user_id=user.id).order_by(Task.created_at.desc()).all()
    
    # Get session messages (old inbox messages)
    messages = session.get('inbox', [])
    
    return render_template('inbox.html', messages=messages, tasks=tasks, user=user)

@app.route('/debug_calls')
def debug_calls():
    """Debug route to check if calls exist in database"""
    try:
        calls = Call.query.all()
        user_id = session.get('user_id')
        user_calls = Call.query.filter_by(user_id=user_id).all() if user_id else []
        
        return f"""
        <h2>Database Debug Info</h2>
        <p><strong>Total calls in DB:</strong> {len(calls)}</p>
        <p><strong>Your calls (user_id={user_id}):</strong> {len(user_calls)}</p>
        <p><strong>Your calls data:</strong></p>
        <ul>
        {chr(10).join([f'<li>ID: {c.id}, Status: {c.status}, Scenario: {c.scenario[:30]}...</li>' for c in user_calls])}
        </ul>
        <p><a href="{url_for('history')}">Go to History</a></p>
        """
    except Exception as e:
        return f"<h2>Error: {e}</h2>"

with app.app_context():
    inspector = inspect(db.engine)
    
    # Add profile_pic column if missing
    if 'user' in inspector.get_table_names():
        existing_columns = [col['name'] for col in inspector.get_columns('user')]
        if 'profile_pic' not in existing_columns:
            try:
                db.session.execute(text('ALTER TABLE user ADD COLUMN profile_pic VARCHAR(200)'))
                db.session.commit()
            except:
                pass
    
    # Ensure all tables exist
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
