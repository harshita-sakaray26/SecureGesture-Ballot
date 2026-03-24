from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import os
import cv2
import numpy as np
from datetime import datetime
import base64
from gesture_security import log_security_event

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# Import your face recognition modules
try:
    from dataset import create_dataset
    from recognition import face_rec
except ImportError:
    # Mock functions if modules can't be imported
    def create_dataset(name):
        print(f"Mock: Creating dataset for {name}")
        return name
    
    def face_rec():
        print("Mock: Face recognition")
        return "MockUser"

# Database initialization
def init_db():
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    # NOTE: Do NOT drop tables here - initialization should be non-destructive.
    # The function will create missing tables/columns but will not remove existing data.
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT,
            password TEXT NOT NULL,
            gender TEXT,
            dob TEXT,
            state TEXT,
            district TEXT,
            constituency TEXT,
            face_trained INTEGER DEFAULT 0,
            photo_approved INTEGER DEFAULT 0,
            has_voted INTEGER DEFAULT 0,
            language TEXT DEFAULT 'en',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Deleted Voters table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS deleted_voters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            voter_id TEXT,
            name TEXT NOT NULL,
            gender TEXT,
            dob TEXT,
            address TEXT,
            state TEXT,
            district TEXT,
            constituency TEXT,
            face_data TEXT,
            election_type TEXT,
            deletion_reason TEXT,
            deleted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            deleted_by TEXT,
            created_at TIMESTAMP
        )
    ''')
    print("✅ Table 'deleted_voters' checked/created successfully!")
    
    # Check if photo_approved column exists, if not add it
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'photo_approved' not in columns:
        cursor.execute('ALTER TABLE users ADD COLUMN photo_approved INTEGER DEFAULT 0')
        print("Added photo_approved column to users table")
    
    # Parties table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            symbol TEXT,
            leader TEXT,
            constituency TEXT
        )
    ''')
    
    # Votes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            party_id INTEGER,
            constituency TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (party_id) REFERENCES parties(id)
        )
    ''')
    
    # Check if user_id column exists in votes table, if not add it
    cursor.execute("PRAGMA table_info(votes)")
    columns = [column[1] for column in cursor.fetchall()]
    if 'user_id' not in columns:
        cursor.execute('ALTER TABLE votes ADD COLUMN user_id INTEGER')
        print("Added user_id column to votes table")
    
    # Results table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            party_id INTEGER,
            constituency TEXT,
            votes INTEGER DEFAULT 0,
            announced INTEGER DEFAULT 0,
            FOREIGN KEY (party_id) REFERENCES parties(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("Database initialized successfully!")

# Helper function to save base64 images
def save_base64_images(name, base64_images):
    """Save base64 encoded images to file system"""
    try:
        # Keep original name for recognition but use safe name for file system
        original_name = name
        safe_name = name.replace(' ', '_')
        
        # Create directory for storing face images for training using original name
        id_folder = '20170512-110547/ids'
        train_folder = os.path.join(id_folder, original_name)
        os.makedirs(train_folder, exist_ok=True)
        
        # Create directory for storing face images for display using safe name
        display_folder = os.path.join('static/face_images', safe_name)
        os.makedirs(display_folder, exist_ok=True)
        
        saved_count = 0
        for i, img_data in enumerate(base64_images):
            if img_data.startswith('data:image'):
                # Remove data URL prefix
                header, img_data = img_data.split(',', 1)
            
            # Decode base64 image
            img_bytes = base64.b64decode(img_data)
            nparr = np.frombuffer(img_bytes, np.uint8)
            
            # Convert to OpenCV format
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is not None:
                try:
                    # Save for training
                    train_filename = os.path.join(train_folder, f"{i}.jpg")
                    cv2.imwrite(train_filename, img)
                    
                    # Save for display (in static folder)
                    display_filename = os.path.join(display_folder, f"{i}.jpg")
                    cv2.imwrite(display_filename, img)
                    
                    saved_count += 1
                except Exception as e:
                    print(f"Error saving image {i}: {str(e)}")
                    continue
        
        return saved_count > 0
    except Exception as e:
        print(f"Error saving images: {str(e)}")
        return False

# Home page
@app.route('/')
def index():
    return render_template('index.html')

# User registration page
@app.route('/user/register', methods=['GET', 'POST'])
def user_register():
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        name = request.form['name']
        email = request.form['email']
        gender = request.form['gender']
        dob = request.form['dob']
        state = request.form['state']
        district = request.form['district']
        constituency = request.form['constituency']
        language = request.form.get('language', 'en')  # Default to English if not provided
        password = hashlib.sha256(request.form['password'].encode()).hexdigest()
        
        # Get captured face images
        face_images = []
        for key in request.form:
            if key.startswith('face_image_'):
                face_images.append(request.form[key])
        
        conn = sqlite3.connect('evoting.db', timeout=20.0)
        cursor = conn.cursor()
        
        try:
            # Check if photo_approved column exists
            cursor.execute("PRAGMA table_info(users)")
            columns = [column[1] for column in cursor.fetchall()]
            
            if 'photo_approved' in columns:
                cursor.execute('''INSERT INTO users 
                                 (voter_id, name, email, password, gender, dob, state, district, constituency, face_trained, photo_approved, language) 
                                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                              (voter_id, name, email, password, gender, dob, state, district, constituency, 0, 0, language))
            else:
                cursor.execute('''INSERT INTO users 
                                 (voter_id, name, email, password, gender, dob, state, district, constituency, face_trained, language) 
                                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                              (voter_id, name, email, password, gender, dob, state, district, constituency, 0, language))
            conn.commit()
            
            # Save face images if provided
            if face_images:
                face_saved = save_base64_images(name, face_images)
                if face_saved:
                    cursor.execute('UPDATE users SET face_trained = 1 WHERE voter_id = ?', (voter_id,))
                    conn.commit()
                    conn.close()
                    flash('Registration successful! Face data captured. Please wait for admin approval.', 'success')
                    return redirect(url_for('user_login'))
                else:
                    conn.close()
                    flash('Registration successful but face registration failed! Please contact admin.', 'error')
            else:
                conn.close()
                flash('Registration successful but no face images provided!', 'error')
                
        except sqlite3.IntegrityError:
            conn.close()
            flash('Voter ID already exists!', 'error')
    
    return render_template('user_register.html')

# Admin login
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = hashlib.sha256(request.form['password'].encode()).hexdigest()
        
        # Simple admin authentication
        if username == 'admin' and password == hashlib.sha256('admin123'.encode()).hexdigest():
            session['admin_logged_in'] = True
            flash('Admin login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid admin credentials!', 'error')
    
    return render_template('admin_login.html')

# User login
@app.route('/user/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        voter_id = request.form['voter_id']
        password = hashlib.sha256(request.form['password'].encode()).hexdigest()
        state = request.form['state']
        district = request.form['district']
        constituency = request.form['constituency']
        
        conn = sqlite3.connect('evoting.db', timeout=20.0)
        cursor = conn.cursor()
        
        # Check if photo_approved column exists
        cursor.execute("PRAGMA table_info(users)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'photo_approved' in columns:
            cursor.execute('SELECT id, name, state, district, constituency, has_voted, face_trained, photo_approved FROM users WHERE voter_id = ? AND password = ?', 
                          (voter_id, password))
        else:
            cursor.execute('SELECT id, name, state, district, constituency, has_voted, face_trained, 0 as photo_approved FROM users WHERE voter_id = ? AND password = ?', 
                          (voter_id, password))
        
        user = cursor.fetchone()
        
        if user:
            user_id, user_name, user_state, user_district, user_constituency, has_voted, face_trained, photo_approved = user
            
            # Check state (case-insensitive and trim whitespace)
            if user_state.strip().lower() != state.strip().lower():
                flash(f'Invalid state for this voter! Expected: {user_state}, Got: {state}', 'error')
                return render_template('user_login.html')
                
            # Check district (case-insensitive and trim whitespace)
            if user_district.strip().lower() != district.strip().lower():
                flash(f'Invalid district for this voter! Expected: {user_district}, Got: {district}', 'error')
                return render_template('user_login.html')
                
            # Check constituency (case-insensitive and trim whitespace)
            if user_constituency.strip().lower() != constituency.strip().lower():
                flash(f'Invalid constituency for this voter! Expected: {user_constituency}, Got: {constituency}', 'error')
                return render_template('user_login.html')
            
            # Check if photo is approved
            if not photo_approved:
                flash('Your photo is pending admin approval. Please wait for approval.', 'error')
                return render_template('user_login.html')
            
            # Check if face is trained
            if not face_trained:
                flash('Face data not registered. Please contact admin.', 'error')
                return render_template('user_login.html')
            
            # Proceed to camera verification page which will call server-side Python recognizer
            # This avoids popping the camera here and lets the client trigger recognition explicitly.
            conn.close()
            return render_template('user_camera_verify.html', voter_id=voter_id, user_name=user_name)
        else:
            flash('Invalid credentials', 'error')
        
        conn.close()
    
    return render_template('user_login.html')

# User dashboard
@app.route('/user/dashboard')
def user_dashboard():
    if not session.get('user_id'):
        return redirect(url_for('user_login'))
    
    # Get parties in user's constituency
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # First get the user's current voting status
        cursor.execute('SELECT has_voted FROM users WHERE id = ?', (session['user_id'],))
        user_has_voted = cursor.fetchone()[0]
        # Update session with fresh status
        session['has_voted'] = user_has_voted
        
        # Get parties in constituency
        cursor.execute('SELECT id, name, symbol, leader FROM parties WHERE constituency = ?', 
                      (session['constituency'],))
        parties = cursor.fetchall()
        
        # Check if results are announced
        cursor.execute('SELECT COUNT(*) FROM results WHERE constituency = ? AND announced = 1', 
                      (session['constituency'],))
        results_announced = cursor.fetchone()[0] > 0
        
        return render_template('user_dashboard.html', 
                              user_name=session['user_name'],
                              voter_id=session['voter_id'],
                              constituency=session['constituency'],
                              parties=parties,
                              has_voted=user_has_voted,
                              results_announced=results_announced)
                              
    except Exception as e:
        print(f"Dashboard error: {str(e)}")
        flash('Error loading dashboard. Please try again.', 'error')
        return redirect(url_for('index'))
    finally:
        conn.close()

# Voting page
@app.route('/voting')
def voting():
    if not session.get('user_id'):
        return redirect(url_for('user_login'))
    
    if session.get('has_voted'):
        flash('You have already voted!', 'error')
        return redirect(url_for('user_dashboard'))
    
    # Check if user has completed gesture demo
    if not session.get('gesture_demo_completed'):
        flash('Please complete the gesture demo before voting!', 'info')
        return redirect(url_for('gesture_demo'))
    
    # Get parties in user's constituency
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, name, symbol, leader FROM parties WHERE constituency = ?', 
                  (session['constituency'],))
    parties = cursor.fetchall()
    
    conn.close()
    
    return render_template('voting.html', parties=parties)

# Gesture demo page
@app.route('/user/gesture_demo')
def gesture_demo():
    if not session.get('user_id'):
        return redirect(url_for('user_login'))
    
    return render_template('gesture_demo.html')

# Start recognition endpoint (calls Python/OpenCV popup)
@app.route('/start_recognition', methods=['POST'])
def start_recognition():
    try:
        data = request.get_json() or {}
        voter_id = data.get('voter_id')
        if not voter_id:
            return jsonify({'success': False, 'message': 'Missing voter_id'}), 400

        conn = sqlite3.connect('evoting.db', timeout=20.0)
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM users WHERE voter_id = ?', (voter_id,))
        user = cursor.fetchone()
        if not user:
            conn.close()
            return jsonify({'success': False, 'message': 'User not found'}), 404

        user_id, user_name = user

        # Run server-side recognizer which will open a camera window and wait for 'r' key
        recognized_name = face_rec()

        # Normalize and compare
        if recognized_name and recognized_name.replace(' ', '_').lower() == user_name.replace(' ', '_').lower():
            # Set session and return success
            session['user_id'] = user_id
            session['user_name'] = user_name
            session['voter_id'] = voter_id
            # load other session fields
            cursor.execute('SELECT constituency, has_voted, language FROM users WHERE id = ?', (user_id,))
            r = cursor.fetchone()
            if r:
                session['constituency'] = r[0]
                session['has_voted'] = r[1]
                session['language'] = r[2] or 'en'

            conn.close()
            return jsonify({'success': True, 'recognized_name': recognized_name, 'message': 'Face verified'})
        else:
            conn.close()
            return jsonify({'success': False, 'recognized_name': recognized_name or 'Unknown', 'expected': user_name, 'message': 'Face recognition failed'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500


# Mark gesture demo as completed
@app.route('/user/complete_demo', methods=['POST'])
def complete_demo():
    if not session.get('user_id'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    session['gesture_demo_completed'] = True
    return jsonify({'success': True, 'message': 'Demo completed successfully!'})

# Verify voter's face during gesture voting
@app.route('/verify_voter_face', methods=['POST'])
def verify_voter_face():
    if not session.get('user_id'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
        
    if 'frame' not in request.files:
        return jsonify({'success': False, 'message': 'No frame provided'})
        
    try:
        # Save frame temporarily
        frame = request.files['frame']
        temp_path = os.path.join('temp', f'verify_{session["user_id"]}.jpg')
        os.makedirs('temp', exist_ok=True)
        frame.save(temp_path)
        
        # Run face recognition
        recognized_name = face_rec(temp_path)
        
        # Clean up
        os.remove(temp_path)
        
        # Verify identity
        if not recognized_name or recognized_name.replace(' ', '_').lower() != session['user_name'].replace(' ', '_').lower():
            log_security_event("FACE_VERIFICATION_FAILED", session['voter_id'], 
                             f"Expected: {session['user_name']}, Got: {recognized_name or 'Unknown'}")
            return jsonify({'success': False, 'message': 'Face verification failed'})
            
        return jsonify({'success': True, 'message': 'Face verified'})
        
    except Exception as e:
        log_security_event("FACE_VERIFICATION_ERROR", session['voter_id'], str(e))
        return jsonify({'success': False, 'message': str(e)})

# Process vote with gesture verification
@app.route('/user/process_vote', methods=['POST'])
def process_vote():
    if not session.get('user_id'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    if session.get('has_voted'):
        return jsonify({'success': False, 'message': 'You have already voted!'})
    
    party_id = request.json.get('party_id')
    gesture_sequence = request.json.get('gesture_sequence', [])
    
    if not party_id:
        return jsonify({'success': False, 'message': 'No party selected'})
    
    # Set timeout to handle database locks
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    # Enable WAL mode for better concurrency
    conn.execute('PRAGMA journal_mode=WAL')
    cursor = conn.cursor()
    
    try:
        # Check if user_id column exists in votes table
        cursor.execute("PRAGMA table_info(votes)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Check which columns exist and use the appropriate one
        has_user_id = 'user_id' in columns
        has_voter_id = 'voter_id' in columns
        
        # Insert vote based on available columns
        if has_voter_id:
            # Use voter_id column
            cursor.execute('INSERT INTO votes (voter_id, party_id, constituency) VALUES (?, ?, ?)', 
                          (session['voter_id'], party_id, session['constituency']))
        elif has_user_id:
            # Use user_id column
            cursor.execute('INSERT INTO votes (user_id, party_id, constituency) VALUES (?, ?, ?)', 
                          (session['user_id'], party_id, session['constituency']))
        else:
            # Try both
            try:
                cursor.execute('INSERT INTO votes (user_id, party_id, constituency) VALUES (?, ?, ?)', 
                              (session['user_id'], party_id, session['constituency']))
            except:
                cursor.execute('INSERT INTO votes (voter_id, party_id, constituency) VALUES (?, ?, ?)', 
                              (session['voter_id'], party_id, session['constituency']))
        
        # Update user's voting status
        cursor.execute('UPDATE users SET has_voted = 1 WHERE id = ?', (session['user_id'],))
        
        session['has_voted'] = 1
        
        conn.commit()
        
    except sqlite3.OperationalError as e:
        conn.rollback()
        raise e
    finally:
        conn.close()
    
    return jsonify({'success': True, 'message': 'Vote recorded successfully!'})

# Admin dashboard
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    # Get statistics
    cursor.execute('SELECT COUNT(*) FROM users')
    total_users = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM parties')
    total_parties = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM votes')
    total_votes = cursor.fetchone()[0]
    
    cursor.execute('SELECT COUNT(*) FROM users WHERE has_voted = 1')
    voted_users = cursor.fetchone()[0]
    
    # Get deleted voters
    cursor.execute('''
        SELECT voter_id, name, constituency, deletion_reason, deleted_at, deleted_by 
        FROM deleted_voters 
        ORDER BY deleted_at DESC
    ''')
    deleted_voters = [dict(zip(['voter_id', 'name', 'constituency', 'deletion_reason', 'deleted_at', 'deleted_by'], row)) 
                     for row in cursor.fetchall()]
    
    # Get vote count by party
    cursor.execute('''
        SELECT p.name, COUNT(v.id) 
        FROM parties p 
        LEFT JOIN votes v ON p.id = v.party_id 
        GROUP BY p.id, p.name
    ''')
    party_votes = cursor.fetchall()

    # Get all users with photo approval status and check if photo files exist on disk
    cursor.execute('SELECT voter_id, name, constituency, has_voted, photo_approved, face_trained FROM users')
    raw_users = cursor.fetchall()

    users = []
    for row in raw_users:
        voter_id, name, constituency, has_voted, photo_approved, face_trained = row
        safe_name = name.replace(' ', '_') if name else ''
        # Check for display image (static/face_images/<safe_name>/0.jpg)
        photo_path = os.path.join('static', 'face_images', safe_name, '0.jpg')
        photo_exists = os.path.exists(photo_path)
        users.append({
            'voter_id': voter_id,
            'name': name,
            'constituency': constituency,
            'has_voted': has_voted,
            'photo_approved': photo_approved,
            'face_trained': face_trained,
            'photo_exists': photo_exists,
            'safe_name': safe_name
        })

    # Get all parties
    cursor.execute('SELECT id, name, symbol, leader, constituency FROM parties')
    parties = cursor.fetchall()
    
    conn.close()
    
    return render_template('admin_dashboard.html',
                          total_users=total_users,
                          total_parties=total_parties,
                          total_votes=total_votes,
                          voted_users=voted_users,
                          party_votes=party_votes,
                          users=users,
                          parties=parties,
                          deleted_voters=deleted_voters)

# Voter list for approval
@app.route('/admin/voter_list')
def voter_list():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    # Get filter parameters
    filter_state = request.args.get('state', '')
    filter_district = request.args.get('district', '')
    filter_constituency = request.args.get('constituency', '')
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    # Build query with filters
    query = '''
        SELECT voter_id, name, email, gender, dob, state, district, constituency, 
               face_trained, photo_approved, created_at
        FROM users 
        WHERE photo_approved = 0 AND face_trained = 1
    '''
    params = []
    
    if filter_state:
        query += ' AND state = ?'
        params.append(filter_state)
    
    if filter_district:
        query += ' AND district = ?'
        params.append(filter_district)
    
    if filter_constituency:
        query += ' AND constituency = ?'
        params.append(filter_constituency)
    
    query += ' ORDER BY created_at DESC'
    
    cursor.execute(query, params)
    
    pending_voters = []
    for row in cursor.fetchall():
        voter_id, name, email, gender, dob, state, district, constituency, face_trained, photo_approved, created_at = row
        safe_name = name.replace(' ', '_') if name else ''
        
        # Check if photos exist
        photo_folder = os.path.join('static', 'face_images', safe_name)
        photos = []
        if os.path.exists(photo_folder):
            for i in range(5):  # Check for up to 5 photos
                photo_path = os.path.join(photo_folder, f'{i}.jpg')
                if os.path.exists(photo_path):
                    photos.append(f'/static/face_images/{safe_name}/{i}.jpg')
        
        pending_voters.append({
            'voter_id': voter_id,
            'name': name,
            'email': email,
            'gender': gender,
            'dob': dob,
            'state': state,
            'district': district,
            'constituency': constituency,
            'face_trained': face_trained,
            'photo_approved': photo_approved,
            'created_at': created_at,
            'photos': photos,
            'safe_name': safe_name
        })
    
    # Get count with same filters
    count_query = 'SELECT COUNT(*) FROM users WHERE photo_approved = 0 AND face_trained = 1'
    count_params = []
    
    if filter_state:
        count_query += ' AND state = ?'
        count_params.append(filter_state)
    
    if filter_district:
        count_query += ' AND district = ?'
        count_params.append(filter_district)
    
    if filter_constituency:
        count_query += ' AND constituency = ?'
        count_params.append(filter_constituency)
    
    cursor.execute(count_query, count_params)
    pending_count = cursor.fetchone()[0]
    
    conn.close()
    
    return render_template('voter_list.html', 
                          pending_voters=pending_voters,
                          pending_count=pending_count,
                          filter_state=filter_state,
                          filter_district=filter_district,
                          filter_constituency=filter_constituency)

# Deleted voters page
@app.route('/admin/deleted_voters')
def deleted_voters():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    # Get all deleted voters
    cursor.execute('''
        SELECT voter_id, name, address, gender, state, district, 
               constituency, deletion_reason, deleted_at, created_at
        FROM deleted_voters 
        ORDER BY deleted_at DESC
    ''')
    
    deleted_list = []
    for row in cursor.fetchall():
        deleted_list.append({
            'voter_id': row[0],
            'name': row[1],
            'address': row[2],
            'gender': row[3],
            'state': row[4],
            'district': row[5],
            'constituency': row[6],
            'deletion_reason': row[7],
            'deleted_at': row[8],
            'created_at': row[9]
        })
    
    # Get total count of deleted voters
    cursor.execute('SELECT COUNT(*) FROM deleted_voters')
    total_deleted = cursor.fetchone()[0]
    
    conn.close()
    
    return render_template('deleted_voters.html', 
                          deleted_voters=deleted_list,
                          total_deleted=total_deleted)

# Approve photo
@app.route('/admin/approve_photo', methods=['POST'])
def approve_photo():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    voter_id = request.form.get('voter_id')
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        cursor.execute('UPDATE users SET photo_approved = 1 WHERE voter_id = ?', (voter_id,))
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)})

# Reject photo and move to deleted voters
@app.route('/admin/reject_photo', methods=['POST'])
def reject_photo():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    voter_id = request.form.get('voter_id')
    deletion_reason = request.form.get('deletion_reason', 'Photo rejected by admin')
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # Get user data
        cursor.execute('''SELECT voter_id, name, gender, dob, state, district, constituency, created_at, address
                          FROM users WHERE voter_id = ?''', (voter_id,))
        user_data = cursor.fetchone()
        
        if user_data:
            # Insert into deleted_voters table
            cursor.execute('''
                INSERT INTO deleted_voters (voter_id, name, gender, dob, state, district, constituency, 
                                           deletion_reason, address, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_data[0], user_data[1], user_data[2], user_data[3], 
                  user_data[4], user_data[5], user_data[6], deletion_reason, 
                  user_data[8] if len(user_data) > 8 else 'N/A', user_data[7]))
            
            # Delete from users table
            cursor.execute('DELETE FROM users WHERE voter_id = ?', (voter_id,))
            
            conn.commit()
            conn.close()
            return jsonify({'success': True})
        else:
            conn.close()
            return jsonify({'success': False, 'message': 'User not found'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)})

# Add party
@app.route('/admin/add_party', methods=['POST'])
def add_party():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    name = request.form['name']
    symbol = request.form['symbol']
    leader = request.form['leader']
    state = request.form['state']
    district = request.form['district']
    constituency = request.form['constituency']
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # First check if parties table has state and district columns
        cursor.execute("PRAGMA table_info(parties)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # Add state and district columns if they don't exist
        if 'state' not in columns:
            cursor.execute('ALTER TABLE parties ADD COLUMN state TEXT')
        if 'district' not in columns:
            cursor.execute('ALTER TABLE parties ADD COLUMN district TEXT')
        
        # Insert party with state and district
        cursor.execute('''INSERT INTO parties (name, symbol, leader, state, district, constituency) 
                         VALUES (?, ?, ?, ?, ?, ?)''', 
                      (name, symbol, leader, state, district, constituency))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Party added successfully!'})
    except Exception as e:
        conn.close()
        return jsonify({'success': False, 'message': str(e)})

# Remove party
@app.route('/admin/remove_party', methods=['POST'])
def remove_party():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    party_id = request.form['party_id']
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    cursor.execute('DELETE FROM parties WHERE id = ?', (party_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Party removed successfully!'})



# Delete voter (admin)
@app.route('/admin/delete_voter', methods=['POST'])
def delete_voter():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    voter_id = request.form.get('voter_id')
    reason = request.form.get('reason')
    
    if not voter_id or not reason:
        return jsonify({'success': False, 'message': 'Voter ID and reason are required'})
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # Start transaction
        cursor.execute('BEGIN TRANSACTION')
        
        # Get all user data before deletion
        cursor.execute('''
            SELECT id, voter_id, name, gender, dob, address, state, district, constituency, 
                   face_data, election_type, created_at
            FROM users WHERE voter_id = ?
        ''', (voter_id,))
        user = cursor.fetchone()
        
        if user:
            # Store user data in deleted_voters table
            cursor.execute('''
                INSERT INTO deleted_voters 
                (voter_id, name, gender, dob, address, state, district, constituency,
                 face_data, election_type, deletion_reason, deleted_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user[1],  # voter_id
                user[2],  # name
                user[3],  # gender
                user[4],  # dob
                user[5],  # address
                user[6],  # state
                user[7],  # district
                user[8],  # constituency
                user[9],  # face_data
                user[10], # election_type
                reason,   # deletion_reason
                'admin', # deleted_by
                user[11] # created_at
            ))
            
            # Delete from votes table first (if any votes exist)
            cursor.execute('DELETE FROM votes WHERE user_id IN (SELECT id FROM users WHERE voter_id = ?)', (voter_id,))
            
            # Delete the user
            cursor.execute('DELETE FROM users WHERE voter_id = ?', (voter_id,))
            
            # Delete face data files
            try:
                name = user[2]  # user name
                # Try both original name and safe name for training data
                train_folder = os.path.join('20170512-110547/ids', name)
                train_folder_safe = os.path.join('20170512-110547/ids', name.replace(' ', '_'))
                if os.path.exists(train_folder):
                    import shutil
                    shutil.rmtree(train_folder)
                elif os.path.exists(train_folder_safe):
                    import shutil
                    shutil.rmtree(train_folder_safe)
                
                # Try both original name and safe name for display data
                display_folder = os.path.join('static/face_images', name)
                display_folder_safe = os.path.join('static/face_images', name.replace(' ', '_'))
                if os.path.exists(display_folder):
                    import shutil
                    shutil.rmtree(display_folder)
                elif os.path.exists(display_folder_safe):
                    import shutil
                    shutil.rmtree(display_folder_safe)
            except Exception as e:
                print(f"Error deleting face data: {str(e)}")
            
            conn.commit()
            return jsonify({
                'success': True, 
                'message': f'Voter {voter_id} deleted successfully. Reason: {reason}'
            })
        else:
            conn.rollback()
            return jsonify({'success': False, 'message': 'Voter not found'})
            
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': f'Error deleting voter: {str(e)}'})
    finally:
        conn.close()

# Admin get results by location
@app.route('/admin/get_results')
def get_results_by_location():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
        
    state = request.args.get('state')
    district = request.args.get('district')
    constituency = request.args.get('constituency')
    
    if not all([state, district, constituency]):
        return jsonify({'success': False, 'message': 'Missing location parameters'})
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # Get total registered voters in the constituency
        cursor.execute('''
            SELECT COUNT(*) 
            FROM users 
            WHERE state = ? AND district = ? AND constituency = ?
        ''', (state, district, constituency))
        total_voters = cursor.fetchone()[0]
        
        # Get total votes cast in the constituency
        cursor.execute('''
            SELECT COUNT(*) 
            FROM votes 
            WHERE constituency = ?
        ''', (constituency,))
        total_votes = cursor.fetchone()[0]
        
        # Get party-wise vote counts
        cursor.execute('''
            SELECT p.name, COUNT(v.id) as votes
            FROM parties p
            LEFT JOIN votes v ON p.id = v.party_id AND v.constituency = ?
            WHERE p.state = ? AND p.district = ? AND p.constituency = ?
            GROUP BY p.id, p.name
            ORDER BY votes DESC
        ''', (constituency, state, district, constituency))
        party_results = cursor.fetchall()
        
        # Calculate percentages
        results_with_percentage = []
        for party_name, votes in party_results:
            percentage = round((votes / total_votes * 100) if total_votes > 0 else 0, 2)
            results_with_percentage.append({
                'name': party_name,
                'votes': votes,
                'percentage': percentage
            })
        
        # Check if results are announced
        cursor.execute('''
            SELECT announced 
            FROM results 
            WHERE constituency = ? 
            LIMIT 1
        ''', (constituency,))
        result = cursor.fetchone()
        is_announced = bool(result[0]) if result else False
        
        voter_turnout = round((total_votes / total_voters * 100) if total_voters > 0 else 0, 2)
        
        return jsonify({
            'success': True,
            'total_voters': total_voters,
            'total_votes': total_votes,
            'voter_turnout': voter_turnout,
            'party_results': results_with_percentage,
            'is_announced': is_announced
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        conn.close()

# Admin announce results
@app.route('/admin/announce_results', methods=['POST'])
def announce_results():
    if not session.get('admin_logged_in'):
        return jsonify({'success': False, 'message': 'Unauthorized'})
    
    data = request.get_json()
    state = data.get('state')
    district = data.get('district')
    constituency = data.get('constituency')
    
    if not all([state, district, constituency]):
        return jsonify({'success': False, 'message': 'Missing location parameters'})
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # Start transaction
        cursor.execute('BEGIN TRANSACTION')
        
        # Get party-wise vote counts
        cursor.execute('''
            SELECT p.id, COUNT(v.id) as votes
            FROM parties p
            LEFT JOIN votes v ON p.id = v.party_id AND v.constituency = ?
            WHERE p.state = ? AND p.district = ? AND p.constituency = ?
            GROUP BY p.id
        ''', (constituency, state, district, constituency))
        
        party_results = cursor.fetchall()
        
        # Insert or update results and mark as announced
        for party_id, votes in party_results:
            cursor.execute('''
                INSERT OR REPLACE INTO results (party_id, constituency, votes, announced)
                VALUES (?, ?, ?, 1)
            ''', (party_id, constituency, votes))
        
        conn.commit()
        return jsonify({'success': True, 'message': 'Results announced successfully'})
        
    except Exception as e:
        conn.rollback()
        return jsonify({'success': False, 'message': str(e)})
    finally:
        conn.close()

# User results view
@app.route('/user/results')
def user_results():
    if not session.get('user_id'):
        return redirect(url_for('user_login'))
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    # Get results for user's constituency (only if announced)
    cursor.execute('''
        SELECT p.name, p.symbol, r.votes as vote_count
        FROM parties p
        LEFT JOIN results r ON p.id = r.party_id AND r.constituency = ?
        WHERE p.constituency = ? AND r.announced = 1
        GROUP BY p.id, p.name, p.symbol
        ORDER BY vote_count DESC
    ''', (session['constituency'], session['constituency']))
    
    results = cursor.fetchall()
    
    # Check if results are announced
    cursor.execute('SELECT COUNT(*) FROM results WHERE constituency = ? AND announced = 1', 
                  (session['constituency'],))
    results_announced = cursor.fetchone()[0] > 0
    
    conn.close()
    
    return render_template('results.html', 
                          results=results if results_announced else [],
                          constituency=session['constituency'],
                          user_has_voted=session.get('has_voted', 0),
                          results_announced=results_announced)

# Get user details for photo display
@app.route('/get_user_details/<voter_id>')
def get_user_details(voter_id):
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        cursor.execute('SELECT name, voter_id, face_trained, state, district, constituency FROM users WHERE voter_id = ?', (voter_id,))
        user = cursor.fetchone()
        
        if user and user[2]: # If user exists and face is trained
            return jsonify({
                'success': True,
                'name': user[0],
                'voter_id': user[1],
                'state': user[3],
                'district': user[4],
                'constituency': user[5]
            })
        return jsonify({
            'success': False,
            'message': 'User not found or no photo available'
        })
    finally:
        conn.close()

# Update user language preference
@app.route('/update_language', methods=['POST'])
def update_language():
    if not session.get('user_id'):
        return jsonify({'success': False, 'message': 'User not logged in'})
    
    language = request.form.get('language', 'en')
    if language not in ['en', 'kn', 'te', 'hi']:
        return jsonify({'success': False, 'message': 'Invalid language'})
    
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        cursor.execute('UPDATE users SET language = ? WHERE id = ?', (language, session['user_id']))
        conn.commit()
        session['language'] = language
        return jsonify({'success': True, 'message': 'Language updated successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})
    finally:
        conn.close()

# Logout
@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'info')
    return redirect(url_for('index'))

# Main
if __name__ == '__main__':
    # Initialize DB only if it doesn't exist. This prevents accidental data loss
    # when restarting the app (for example after killing the terminal).
    if not os.path.exists('evoting.db'):
        init_db()
    
        

    app.run(debug=True)
