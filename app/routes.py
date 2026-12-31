"""Flask routes for browsing, searching, and controlling the file index."""

from flask import Blueprint, current_app, jsonify, redirect, render_template, request, url_for

from app.db import clear_index, create_db, query_files
from app.extraction import enrich_file_row
from app.search import list_file_types, normalize_sort

web_bp = Blueprint('web', __name__)


def _get_scanner():
    return current_app.extensions['scanner']


@web_bp.route('/status')
def status():
    scanner = _get_scanner()
    return jsonify(scanner.get_status())


@web_bp.route('/')
def index():
    page = max(1, request.args.get('page', 1, type=int))
    show_junk = request.args.get('show_junk', '0') == '1'
    search_query = request.args.get('q', '').strip()
    sort, direction = normalize_sort(
        request.args.get('sort', 'modified'),
        request.args.get('dir', 'desc'),
    )

    raw_files, total, total_pages, page = query_files(
        db_path=current_app.config['DB_PATH'],
        show_junk=show_junk,
        search_query=search_query or None,
        sort=sort,
        direction=direction,
        page=page,
        per_page=current_app.config['PER_PAGE'],
    )

    files = [
        enrich_file_row(name, path, size, modified)
        for name, path, size, modified in raw_files
    ]

    scanner = _get_scanner()
    meta = scanner.get_metadata()
    types = list_file_types(meta)
    scan_status = scanner.get_status()

    return render_template(
        'index.html',
        files=files,
        meta=meta,
        types=types,
        page=page,
        total_pages=total_pages,
        total=total,
        show_junk=show_junk,
        search_query=search_query,
        sort=sort,
        direction=direction,
        scanning=scan_status['scanning'],
        progress_count=scan_status['file_count'],
        progress_dir=scan_status['current_dir'],
    )


@web_bp.route('/action', methods=['POST'])
def action():
    action_type = request.form.get('action')
    demo = 'demo' in request.form
    scan_dir = request.form.get('scan_dir') or current_app.config['SCAN_DIR']
    db_path = current_app.config['DB_PATH']
    scanner = _get_scanner()

    if action_type == 'initialize':
        if 'clear' in request.form:
            clear_index(db_path)
        create_db(db_path)
    elif action_type == 'scan':
        scanner.start_scan(scan_dir, demo_mode=demo)
    elif action_type == 'stop':
        scanner.stop_scan()

    return redirect(url_for('web.index'))
