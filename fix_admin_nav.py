import re

# Read the file
with open('templates/admin_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Find the sidebar navigation section
pattern = r'(<ul class="sidebar-nav">.*?<li><a href="#dashboard"[^>]*>.*?Dashboard</a></li>)(.*?)(</ul>)'

def replacement(match):
    opening = match.group(1)
    closing = match.group(3)
    
    new_links = '''
                <li><a href="{{ url_for('voter_list') }}"><i class="fas fa-list-alt"></i> Voter List</a></li>
                <li><a href="{{ url_for('deleted_voters') }}"><i class="fas fa-trash-alt"></i> Deleted Voters</a></li>
                <li><a href="#parties"><i class="fas fa-landmark"></i> Party Management</a></li>
                <li><a href="#results"><i class="fas fa-chart-bar"></i> Results</a></li>
                <li><a href="{{ url_for('logout') }}"><i class="fas fa-sign-out-alt"></i> Logout</a></li>
            '''
    
    return opening + new_links + closing

content = re.sub(pattern, replacement, content, flags=re.DOTALL)

# Write back
with open('templates/admin_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Successfully added Voter List and Deleted Voters links to admin sidebar!")
