import sqlite3
import os
import shutil

def clear_database():
    print("🗑️ Starting database cleanup...")
    
    # Connect to the database
    conn = sqlite3.connect('evoting.db', timeout=20.0)
    cursor = conn.cursor()
    
    try:
        # Start transaction
        cursor.execute('BEGIN TRANSACTION')
        
        # Clear all tables
        cursor.execute('DELETE FROM votes')
        cursor.execute('DELETE FROM results')
        cursor.execute('DELETE FROM parties')
        
        # Get all users first to delete their face data
        cursor.execute('SELECT name FROM users')
        users = cursor.fetchall()
        
        # Delete all users
        cursor.execute('DELETE FROM users')
        
        # Commit the transaction
        conn.commit()
        print("✅ Database tables cleared successfully!")
        
        # Delete face data for all users
        print("🗑️ Removing face data...")
        for user in users:
            user_name = user[0].replace(' ', '_')  # Replace spaces with underscores
            
            # Delete training data
            train_folder = os.path.join('20170512-110547/ids', user_name)
            if os.path.exists(train_folder):
                shutil.rmtree(train_folder)
                print(f"✅ Removed training data for {user_name}")
            
            # Delete display data
            display_folder = os.path.join('static/face_images', user_name)
            if os.path.exists(display_folder):
                shutil.rmtree(display_folder)
                print(f"✅ Removed display images for {user_name}")
        
        print("✅ All face data removed successfully!")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error clearing data: {str(e)}")
        raise e
    finally:
        conn.close()

if __name__ == '__main__':
    try:
        clear_database()
        print("\n🎉 All data cleared successfully! The system is ready for a fresh demo.")
    except Exception as e:
        print(f"\n❌ Failed to clear data: {str(e)}")