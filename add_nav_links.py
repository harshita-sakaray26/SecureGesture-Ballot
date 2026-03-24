with open('templates/admin_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the sidebar nav section and add two new links
old_nav = '''            <ul class="sidebar-nav">
                <li><a href="#dashboard" class="active"><i class="fas fa-tachometer-alt"></i> Dashboard</a></li>
                <li><a href="#photo-approval"><i class="fas fa-camera"></i> Photo Approval</a></li>'''

new_nav = '''            <ul class="sidebar-nav">
                <li><a href="#dashboard" class="active"><i class="fas fa-tachometer-alt"></i> Dashboard</a></li>
                <li><a href="{{ url_for('voter_list') }}"><i class="fas fa-list-alt"></i> Voter List</a></li>
                <li><a href="#photo-approval"><i class="fas fa-camera"></i> Photo Approval</a></li>
                <li><a href="{{ url_for('deleted_voters') }}"><i class="fas fa-trash-alt"></i> Deleted Voters</a></li>'''

content = content.replace(old_nav, new_nav)

with open('templates/admin_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Navigation links added successfully!")
