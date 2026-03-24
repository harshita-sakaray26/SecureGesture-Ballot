with open('templates/admin_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace list indices with dictionary keys
content = content.replace('{{ user[0] }}', '{{ user.voter_id }}')
content = content.replace('{{ user[1] }}', '{{ user.name }}')
content = content.replace('{{ user[2] }}', '{{ user.constituency }}')
content = content.replace('user[4]', 'user.photo_approved')
content = content.replace('user[5]', 'user.face_trained')

# Add Photo column header
content = content.replace(
    '<th>Voter ID</th>',
    '<th>Photo</th>\n                                <th>Voter ID</th>'
)

# Add Photo column data
content = content.replace(
    '<tr>\n                                <td>{{ user.voter_id }}</td>',
    '''<tr>
                                <td>
                                    {% if user.photo_exists %}
                                    <img src="{{ url_for('static', filename='face_images/' + user.safe_name + '/0.jpg') }}" 
                                         alt="Photo" 
                                         style="width:60px;height:60px;object-fit:cover;border-radius:8px;border:2px solid #ddd;">
                                    {% else %}
                                    <div style="width:60px;height:60px;background:#f0f0f0;display:flex;align-items:center;justify-content:center;border-radius:8px;color:#999;font-size:10px;">No Photo</div>
                                    {% endif %}
                                </td>
                                <td>{{ user.voter_id }}</td>'''
)

with open('templates/admin_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Template updated successfully!")
print("Changes made:")
print("1. Replaced user[0-5] with user.voter_id, user.name, etc.")
print("2. Added Photo column to table")
