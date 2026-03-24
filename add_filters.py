with open('templates/voter_list.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Add filter styles before </style>
filter_styles = """
        /* Filter Section */
        .filter-section {
            background: white;
            padding: 25px;
            border-radius: 15px;
            margin-bottom: 20px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
        }
        
        .filter-header {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 20px;
            font-size: 18px;
            font-weight: 600;
            color: #667eea;
        }
        
        .filter-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .filter-group label {
            display: block;
            margin-bottom: 8px;
            font-size: 14px;
            font-weight: 500;
            color: #333;
        }
        
        .filter-select {
            width: 100%;
            padding: 10px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 14px;
            transition: border-color 0.2s;
        }
        
        .filter-select:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .filter-buttons {
            display: flex;
            gap: 10px;
        }
        
        .filter-btn {
            padding: 10px 25px;
            border: none;
            border-radius: 8px;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s;
        }
        
        .filter-btn-apply {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }
        
        .filter-btn-apply:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        
        .filter-btn-clear {
            background: #f5f5f5;
            color: #666;
        }
        
        .filter-btn-clear:hover {
            background: #e0e0e0;
        }
"""

content = content.replace('    </style>', filter_styles + '    </style>')

# Add filter section HTML after the header div and before the content div
filter_html = """
        <!-- Filter Section -->
        <div class="filter-section">
            <div class="filter-header">
                <i class="fas fa-filter"></i>
                Filter Voters
            </div>
            <form id="filterForm" method="GET" action="{{ url_for('voter_list') }}">
                <div class="filter-grid">
                    <div class="filter-group">
                        <label for="filterState">State</label>
                        <select class="filter-select" name="state" id="filterState" onchange="updateFilterDistricts()">
                            <option value="">All States</option>
                        </select>
                    </div>
                    <div class="filter-group">
                        <label for="filterDistrict">District</label>
                        <select class="filter-select" name="district" id="filterDistrict" onchange="updateFilterConstituencies()" disabled>
                            <option value="">All Districts</option>
                        </select>
                    </div>
                    <div class="filter-group">
                        <label for="filterConstituency">Constituency</label>
                        <select class="filter-select" name="constituency" id="filterConstituency" disabled>
                            <option value="">All Constituencies</option>
                        </select>
                    </div>
                </div>
                <div class="filter-buttons">
                    <button type="submit" class="filter-btn filter-btn-apply">
                        <i class="fas fa-check"></i> Apply Filters
                    </button>
                    <button type="button" class="filter-btn filter-btn-clear" onclick="clearFilters()">
                        <i class="fas fa-times"></i> Clear Filters
                    </button>
                </div>
            </form>
        </div>

"""

content = content.replace('        </div>\n\n        <div class="content">', '        </div>\n' + filter_html + '\n        <div class="content">')

# Add location_data.js script before closing </head>
location_script = '    <script src="{{ url_for(\'static\', filename=\'js/location_data.js\') }}"></script>\n'
content = content.replace('</head>', location_script + '</head>')

# Add filter initialization script before closing </body>
filter_script = """
    <script>
        // Load location data and initialize filters
        document.addEventListener('DOMContentLoaded', function() {
            // Populate states
            const stateSelect = document.getElementById('filterState');
            if (typeof stateData !== 'undefined') {
                Object.keys(stateData).forEach(state => {
                    const option = document.createElement('option');
                    option.value = state;
                    option.textContent = state;
                    stateSelect.appendChild(option);
                });
            }
            
            // Restore filter values if any
            const filterState = "{{ filter_state }}";
            const filterDistrict = "{{ filter_district }}";
            const filterConstituency = "{{ filter_constituency }}";
            
            if (filterState) {
                stateSelect.value = filterState;
                updateFilterDistricts();
                
                if (filterDistrict) {
                    document.getElementById('filterDistrict').value = filterDistrict;
                    updateFilterConstituencies();
                    
                    if (filterConstituency) {
                        document.getElementById('filterConstituency').value = filterConstituency;
                    }
                }
            }
        });
        
        function updateFilterDistricts() {
            const state = document.getElementById('filterState').value;
            const districtSelect = document.getElementById('filterDistrict');
            const constituencySelect = document.getElementById('filterConstituency');
            
            districtSelect.innerHTML = '<option value="">All Districts</option>';
            constituencySelect.innerHTML = '<option value="">All Constituencies</option>';
            
            if (state && typeof stateData !== 'undefined' && stateData[state]) {
                stateData[state].districts.forEach(district => {
                    const option = document.createElement('option');
                    option.value = district;
                    option.textContent = district;
                    districtSelect.appendChild(option);
                });
                districtSelect.disabled = false;
                constituencySelect.disabled = true;
            } else {
                districtSelect.disabled = true;
                constituencySelect.disabled = true;
            }
        }
        
        function updateFilterConstituencies() {
            const state = document.getElementById('filterState').value;
            const district = document.getElementById('filterDistrict').value;
            const constituencySelect = document.getElementById('filterConstituency');
            
            constituencySelect.innerHTML = '<option value="">All Constituencies</option>';
            
            if (state && district && typeof stateData !== 'undefined' && stateData[state]) {
                const constituencies = stateData[state].constituencies.filter(c => c.district === district);
                constituencies.forEach(c => {
                    const option = document.createElement('option');
                    option.value = c.name;
                    option.textContent = c.name;
                    constituencySelect.appendChild(option);
                });
                constituencySelect.disabled = false;
            } else {
                constituencySelect.disabled = true;
            }
        }
        
        function clearFilters() {
            window.location.href = "{{ url_for('voter_list') }}";
        }
    </script>
"""

content = content.replace('</body>', filter_script + '</body>')

with open('templates/voter_list.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Successfully added filter UI to voter_list.html!")
