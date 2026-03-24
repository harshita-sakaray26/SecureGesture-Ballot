with open('templates/admin_dashboard.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Remove the Photo Approval section completely (lines ~72-129 from the original)
# Find and remove the entire photo-approval div section
photo_section_start = content.find('<div class="content-section" id="photo-approval">')
if photo_section_start != -1:
    # Find the closing div for this section (before 'parties' section)
    photo_section_end = content.find('<div class="content-section" id="parties">', photo_section_start)
    if photo_section_end != -1:
        content = content[:photo_section_start] + content[photo_section_end:]
        print("✅ Removed Photo Approval content section")

# Remove the Photo Approval navigation link from sidebar
old_nav = '<li><a href="#photo-approval"><i class="fas fa-camera"></i> Photo Approval</a></li>'
if old_nav in content:
    content = content.replace(old_nav, '')
    print("✅ Removed Photo Approval navigation link")

with open('templates/admin_dashboard.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✅ Successfully removed Photo Approval section from admin dashboard!")
