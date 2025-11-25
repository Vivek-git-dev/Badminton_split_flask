from flask import Flask, render_template, request, redirect, url_for, send_file, Response, flash
import os
import io
from openpyxl import Workbook
from datetime import datetime

app = Flask(__name__)
# Load secret key from environment for session/flash/CSRF safety
app.config['SECRET_KEY'] = os.environ.get('SHUTTLESPLIT_SECRET') or 'shuttle-split-default-secret'

# Server-side limits (lowered per request)
MAX_MEMBERS = int(os.environ.get('MAX_MEMBERS', '25'))
MAX_DURATION = int(os.environ.get('MAX_DURATION', '10'))

@app.route('/', methods=['GET', 'POST'])
def index():
    """Initial page: choose totals, number of members, duration and mode."""
    if request.method == 'POST':
        # gather initial parameters and redirect to member-entry page
        try:
            court = float(request.form.get('court', '0') or 0)
            shuttle = float(request.form.get('shuttle', '0') or 0)
            num_members = int(request.form.get('num_members', '2') or 2)
            duration = int(request.form.get('duration', '1') or 1)
        except Exception:
            return render_template('index.html', error='Please enter valid numbers', MAX_MEMBERS=MAX_MEMBERS, MAX_DURATION=MAX_DURATION)
        mode = request.form.get('mode', 'attendance')
        # enforce limits early (before building member entry page)
        if not (1 <= num_members <= MAX_MEMBERS):
            return render_template('index.html', error=f'Number of members must be between 1 and {MAX_MEMBERS}')
        if not (1 <= duration <= MAX_DURATION):
            return render_template('index.html', error=f'Duration must be between 1 and {MAX_DURATION} hours')

        # enforce limits early (before building member entry page)
        if not (1 <= num_members <= MAX_MEMBERS):
            return render_template('index.html', error=f'Number of members must be between 1 and {MAX_MEMBERS}', MAX_MEMBERS=MAX_MEMBERS, MAX_DURATION=MAX_DURATION)
        if not (1 <= duration <= MAX_DURATION):
            return render_template('index.html', error=f'Duration must be between 1 and {MAX_DURATION} hours', MAX_MEMBERS=MAX_MEMBERS, MAX_DURATION=MAX_DURATION)

        # pass values as query args
        return redirect(url_for('members', court=court, shuttle=shuttle, num_members=num_members, duration=duration, mode=mode))

    # GET - pass server-side limits into template for client-side validation
    return render_template('index.html', MAX_MEMBERS=MAX_MEMBERS, MAX_DURATION=MAX_DURATION)

@app.route('/members')
def members():
    # Render a form that has member name
    try:
        court = float(request.args.get('court', '0') or 0)
        shuttle = float(request.args.get('shuttle', '0') or 0)
        num_members = int(request.args.get('num_members', '2') or 2)
        duration = int(request.args.get('duration', '1') or 1)
    except Exception:
        return redirect(url_for('index'))
    # enforce limits on GET as well
    if not (1 <= num_members <= MAX_MEMBERS) or not (1 <= duration <= MAX_DURATION):
        return render_template('index.html', error=f'Parameters out of allowed range. Members: 1-{MAX_MEMBERS}, Duration: 1-{MAX_DURATION} hours')
    mode = request.args.get('mode', 'attendance')
    return render_template('members.html', court=court, shuttle=shuttle, num_members=num_members, duration=duration, mode=mode)


def compute_shares_from_form(form, num_members, duration, mode, court, shuttle):
    """Compute shares given the submitted form data. Returns dict for rendering or for CSV."""
    members = []
    for i in range(1, num_members + 1):
        name = form.get(f'name_{i}', f'Member{i}').strip() or f'Member{i}'
        hours = 0.0
        try:
            hours = float(form.get(f'hours_{i}', '0') or 0)
            if hours < 0:
                raise ValueError
        except Exception:
            raise ValueError(f'Invalid hours for {name}')
        members.append({'name': name, 'hours': hours})

    shuttle_per_member = shuttle / num_members if num_members > 0 else 0.0

    if mode == 'attendance':
        # build attendance matrix
        if duration <= 0:
            raise ValueError('Invalid duration')
        attendance = []  # rows per member: list of 0/1
        for i in range(1, num_members + 1):
            row = []
            for h in range(1, duration + 1):
                key = f'att_{i}_{h}'
                val = 1 if form.get(key) == 'on' else 0
                row.append(val)
            attendance.append(row)

        # calculate per-hour court cost and distribute among attendees
        court_per_hour = court / duration if duration > 0 else 0.0
        court_share_by_member = [0.0] * num_members
        for h in range(duration):
            col = [attendance[i][h] for i in range(num_members)]
            count = sum(col)
            if count == 0:
                raise ValueError(f'No attendees for hour {h+1}')
            for i in range(num_members):
                if col[i]:
                    court_share_by_member[i] += court_per_hour / count

        rows = []
        for i, m in enumerate(members):
            court_share = court_share_by_member[i]
            shuttle_share = shuttle_per_member
            total = court_share + shuttle_share
            rows.append({
                'name': m['name'],
                'hours': m['hours'],
                'court_share': court_share,
                'shuttle_share': shuttle_share,
                'total': total,
            })

        return {
            'type': 'attendance',
            'court': court,
            'shuttle': shuttle,
            'duration': duration,
            'court_per_hour': court_per_hour,
            'shuttle_per_member': shuttle_per_member,
            'attendance': attendance,
            'rows': rows,
        }

@app.route('/calculate', methods=['POST'])
def calculate():
    # receive member fields and compute
    try:
        court = float(request.form.get('court', '0') or 0)
        shuttle = float(request.form.get('shuttle', '0') or 0)
        num_members = int(request.form.get('num_members', '0') or 0)
        duration = int(request.form.get('duration', '0') or 0)
        mode = request.form.get('mode', 'attendance')
    except Exception:
        return render_template('members.html', error='Invalid parameters. Please start over.')
    # input limits
    MAX_MEMBERS = 50
    MAX_DURATION = 12
    if not (1 <= num_members <= MAX_MEMBERS):
        return render_template('members.html', court=court, shuttle=shuttle, num_members=num_members, duration=duration, mode=mode, error=f'Number of members must be between 1 and {MAX_MEMBERS}')
    if not (1 <= duration <= MAX_DURATION):
        return render_template('members.html', court=court, shuttle=shuttle, num_members=num_members, duration=duration, mode=mode, error=f'Duration must be between 1 and {MAX_DURATION} hours')

    try:
        data = compute_shares_from_form(request.form, num_members, duration, mode, court, shuttle)
    except ValueError as e:
        return render_template('members.html', court=court, shuttle=shuttle, num_members=num_members, duration=duration, mode=mode, error=str(e))

    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('partials/results_partial.html', data=data)

    # store data in session-less way: offer CSV download via query params (not storing on server)
    return render_template('results.html', data=data)


@app.route('/download_csv', methods=['POST'])
def download_csv():
    # form posts same params again; compute and stream CSV
    try:
        court = float(request.form.get('court', '0') or 0)
        shuttle = float(request.form.get('shuttle', '0') or 0)
        num_members = int(request.form.get('num_members', '0') or 0)
        duration = int(request.form.get('duration', '0') or 0)
        mode = request.form.get('mode', 'attendance')
    except Exception:
        flash('Invalid download parameters. Please recalculate and try again.')
        return redirect(url_for('index'))

    # enforce limits
    MAX_MEMBERS = 50
    MAX_DURATION = 12
    if not (1 <= num_members <= MAX_MEMBERS) or not (1 <= duration <= MAX_DURATION):
        flash('Download parameters out of allowed range. Please recalculate with smaller values.')
        return redirect(url_for('index'))

    try:
        data = compute_shares_from_form(request.form, num_members, duration, mode, court, shuttle)
    except ValueError as e:
        flash(str(e))
        return redirect(url_for('index'))

    # helper to sanitize strings for Excel to prevent formula injection
    def _sanitize_excel(val):
        if isinstance(val, str) and val and val[0] in ('=', '+', '-', '@'):
            return "'" + val
        return val

    # create Excel workbook in-memory using openpyxl
    wb = Workbook()
    ws = wb.active

    ws.append(['Badminton split generated', datetime.now().isoformat()])
    ws.append(['Court booking (total)', float(data.get('court', 0))])
    ws.append(['Shuttlecock (total)', float(data.get('shuttle', 0))])
    if data.get('duration') is not None:
        ws.append(['Duration (hours)', int(data.get('duration', 0))])
    ws.append([])
    ws.append(['Name', 'Hours', 'Court share', 'Shuttle share', 'Total'])
    for row in data['rows']:
        name = _sanitize_excel(row.get('name', ''))
        hours = float(row.get('hours', 0))
        court_share = float(row.get('court_share', 0))
        shuttle_share = float(row.get('shuttle_share', 0))
        total = float(row.get('total', 0))
        ws.append([name, hours, round(court_share, 2), round(shuttle_share, 2), round(total, 2)])
    ws.append([])
    if data.get('type') == 'attendance':
        ws.append(['Court per hour', round(float(data.get('court_per_hour', 0)), 2)])
    else:
        ws.append(['Court per member-hour', round(float(data.get('court_per_unit', 0)), 4)])
    ws.append(['Shuttle per member', round(float(data.get('shuttle_per_member', 0)), 2)])

    mem = io.BytesIO()
    wb.save(mem)
    mem.seek(0)
    filename = f"badminton_split_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    return send_file(mem, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', as_attachment=True, download_name=filename)


if __name__ == '__main__':
    # Run with debug only when explicitly requested via environment
    debug_mode = os.environ.get('FLASK_ENV') == 'development' or os.environ.get('DEBUG') == '1'
    app.run(debug=debug_mode)
