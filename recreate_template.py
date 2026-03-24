import shutil

# Copy from backup if exists or recreate
template_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Deleted Voters - Admin Panel</title>
    <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Poppins', sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; padding: 20px; }
        .container { max-width: 1600px; margin: 0 auto; }
        .header { background: white; padding: 30px; border-radius: 15px; margin-bottom: 30px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); display: flex; justify-content: space-between; align-items: center; }
        .header h1 { color: #667eea; font-size: 32px; display: flex; align-items: center; gap: 15px; }
        .header h1 i { font-size: 36px; }
        .badge { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 8px 20px; border-radius: 50px; font-size: 14px; font-weight: 600; }
        .back-btn { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 12px 30px; border: none; border-radius: 50px; font-size: 16px; font-weight: 600; cursor: pointer; text-decoration: none; display: inline-flex; align-items: center; gap: 10px; transition: transform 0.2s, box-shadow 0.2s; }
        .back-btn:hover { transform: translateY(-2px); box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4); }
        .content { background: white; padding: 30px; border-radius: 15px; box-shadow: 0 10px 40px rgba(0,0,0,0.1); overflow-x: auto; }
        .empty-state { text-align: center; padding: 60px 20px; color: #666; }
        .empty-state i { font-size: 80px; color: #ddd; margin-bottom: 20px; }
        .empty-state h2 { font-size: 24px; margin-bottom: 10px; color: #333; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        thead { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        th { padding: 15px; text-align: left; font-weight: 600; font-size: 12px; text-transform: uppercase; letter-spacing: 0.5px; white-space: nowrap; }
        tbody tr { border-bottom: 1px solid #eee; transition: background 0.2s; }
        tbody tr:hover { background: #f8f9ff; }
        td { padding: 15px; color: #333; font-size: 13px; }
        .voter-id { font-weight: 600; color: #667eea; }
        .location { font-size: 12px; color: #666; }
        .date { font-size: 12px; color: #888; white-space: nowrap; }
        .gender-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 11px; font-weight: 600; }
        .gender-male { background: #e3f2fd; color: #1976d2; }
        .gender-female { background: #fce4ec; color: #c2185b; }
        .gender-other { background: #f3e5f5; color: #7b1fa2; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>
                <i class="fas fa-trash-alt"></i>
                Deleted Voters
                <span class="badge">{{ total_deleted }} Total</span>
            </h1>
            <a href="{{ url_for('admin_dashboard') }}" class="back-btn">
                <i class="fas fa-arrow-left"></i>
                Back to Dashboard
            </a>
        </div>
        <div class="content">
            {% if deleted_voters|length == 0 %}
            <div class="empty-state">
                <i class="fas fa-inbox"></i>
                <h2>No Deleted Voters</h2>
                <p>There are no deleted voter records in the system.</p>
            </div>
            {% else %}
            <table>
                <thead>
                    <tr>
                        <th>Voter ID</th>
                        <th>Name</th>
                        <th>Address</th>
                        <th>Gender</th>
                        <th>Location</th>
                        <th>Deletion Reason</th>
                        <th>Registered</th>
                        <th>Deleted</th>
                    </tr>
                </thead>
                <tbody>
                    {% for voter in deleted_voters %}
                    <tr>
                        <td class="voter-id">{{ voter.voter_id }}</td>
                        <td>{{ voter.name }}</td>
                        <td>{{ voter.address }}</td>
                        <td>
                            {% if voter.gender == 'Male' %}
                            <span class="gender-badge gender-male">{{ voter.gender }}</span>
                            {% elif voter.gender == 'Female' %}
                            <span class="gender-badge gender-female">{{ voter.gender }}</span>
                            {% else %}
                            <span class="gender-badge gender-other">{{ voter.gender }}</span>
                            {% endif %}
                        </td>
                        <td class="location">
                            {{ voter.state }}<br>
                            {{ voter.district }}, {{ voter.constituency }}
                        </td>
                        <td>{{ voter.deletion_reason or 'N/A' }}</td>
                        <td class="date">{{ voter.created_at }}</td>
                        <td class="date">{{ voter.deleted_at }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% endif %}
        </div>
    </div>
</body>
</html>
'''

with open('templates/deleted_voters.html', 'w', encoding='utf-8') as f:
    f.write(template_content)

print("✅ Template recreated successfully with correct schema!")
