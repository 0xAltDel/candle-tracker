import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from app.models import db, CandleHouse, Fragrance, Alias, SocialScore
from sqlalchemy import desc

fragrances_bp = Blueprint('fragrances', __name__)


@fragrances_bp.route('/')
def list_fragrances():
    """List all fragrances with filtering."""
    # Get filter parameters
    search = request.args.get('search', '').strip()
    house_id = request.args.get('house_id', '', type=int)
    price_tier = request.args.get('price_tier', '')
    discontinued = request.args.get('discontinued', '')
    sort_by = request.args.get('sort', 'name')
    order = request.args.get('order', 'asc')

    # Build query
    query = Fragrance.query.join(CandleHouse)

    if search:
        query = query.filter(
            (Fragrance.name.ilike(f'%{search}%')) |
            (Fragrance.description.ilike(f'%{search}%')) |
            (Fragrance.notes_top.ilike(f'%{search}%')) |
            (Fragrance.notes_middle.ilike(f'%{search}%')) |
            (Fragrance.notes_base.ilike(f'%{search}%'))
        )
    if house_id:
        query = query.filter(Fragrance.house_id == house_id)
    if price_tier:
        query = query.filter(CandleHouse.price_tier == price_tier)
    if discontinued == 'yes':
        query = query.filter(Fragrance.discontinued == True)
    elif discontinued == 'no':
        query = query.filter(Fragrance.discontinued == False)

    # Sorting
    if sort_by == 'house':
        sort_column = CandleHouse.name
    elif sort_by == 'price':
        sort_column = Fragrance.price_usd
    else:
        sort_column = getattr(Fragrance, sort_by, Fragrance.name)

    if order == 'desc':
        sort_column = desc(sort_column)
    query = query.order_by(sort_column)

    fragrances = query.all()

    # Get houses for filter dropdown
    houses = CandleHouse.query.order_by(CandleHouse.name).all()
    price_tiers = ['budget', 'mid', 'premium', 'luxury']

    return render_template('fragrances/list.html',
                           fragrances=fragrances,
                           houses=houses,
                           price_tiers=price_tiers,
                           current_filters={
                               'search': search,
                               'house_id': house_id,
                               'price_tier': price_tier,
                               'discontinued': discontinued,
                               'sort': sort_by,
                               'order': order
                           })


@fragrances_bp.route('/new', methods=['GET', 'POST'])
def create_fragrance():
    """Create a new fragrance."""
    houses = CandleHouse.query.order_by(CandleHouse.name).all()
    preselect_house_id = request.args.get('house_id', type=int)

    if request.method == 'POST':
        house_id = request.form.get('house_id', type=int)
        name = request.form.get('name', '').strip()

        if not house_id:
            flash('Please select a candle house.', 'error')
            return render_template('fragrances/form.html', fragrance=None, houses=houses)
        if not name:
            flash('Name is required.', 'error')
            return render_template('fragrances/form.html', fragrance=None, houses=houses)

        # Check if exists
        existing = Fragrance.query.filter_by(house_id=house_id, name=name).first()
        if existing:
            flash(f'A fragrance named "{name}" already exists for this house.', 'error')
            return render_template('fragrances/form.html', fragrance=None, houses=houses)

        fragrance = Fragrance(
            house_id=house_id,
            name=name,
            description=request.form.get('description', '').strip() or None,
            notes_top=request.form.get('notes_top', '').strip() or None,
            notes_middle=request.form.get('notes_middle', '').strip() or None,
            notes_base=request.form.get('notes_base', '').strip() or None,
            release_year=request.form.get('release_year', type=int) or None,
            price_usd=request.form.get('price_usd', type=float) or None,
            size_oz=request.form.get('size_oz', type=float) or None,
            discontinued=request.form.get('discontinued') == 'on'
        )
        db.session.add(fragrance)
        db.session.commit()

        flash(f'Created "{fragrance.name}".', 'success')
        return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance.id))

    return render_template('fragrances/form.html',
                           fragrance=None,
                           houses=houses,
                           preselect_house_id=preselect_house_id)


@fragrances_bp.route('/<int:fragrance_id>')
def view_fragrance(fragrance_id):
    """View a single fragrance."""
    fragrance = Fragrance.query.get_or_404(fragrance_id)

    # Get aliases
    aliases = Alias.query.filter_by(entity_type='fragrance', entity_id=fragrance_id).all()

    # Get latest social score
    latest_score = SocialScore.query.filter_by(
        entity_type='fragrance',
        entity_id=fragrance_id
    ).order_by(desc(SocialScore.score_date)).first()

    # Get score history for chart
    score_history = SocialScore.query.filter_by(
        entity_type='fragrance',
        entity_id=fragrance_id
    ).order_by(SocialScore.score_date).limit(52).all()  # Last year

    return render_template('fragrances/detail.html',
                           fragrance=fragrance,
                           aliases=aliases,
                           latest_score=latest_score,
                           score_history=score_history)


@fragrances_bp.route('/<int:fragrance_id>/edit', methods=['GET', 'POST'])
def edit_fragrance(fragrance_id):
    """Edit a fragrance."""
    fragrance = Fragrance.query.get_or_404(fragrance_id)
    houses = CandleHouse.query.order_by(CandleHouse.name).all()

    if request.method == 'POST':
        house_id = request.form.get('house_id', type=int)
        name = request.form.get('name', '').strip()

        if not house_id:
            flash('Please select a candle house.', 'error')
            return render_template('fragrances/form.html', fragrance=fragrance, houses=houses)
        if not name:
            flash('Name is required.', 'error')
            return render_template('fragrances/form.html', fragrance=fragrance, houses=houses)

        # Check for duplicate (excluding current)
        existing = Fragrance.query.filter(
            Fragrance.house_id == house_id,
            Fragrance.name == name,
            Fragrance.id != fragrance_id
        ).first()
        if existing:
            flash(f'A fragrance named "{name}" already exists for this house.', 'error')
            return render_template('fragrances/form.html', fragrance=fragrance, houses=houses)

        fragrance.house_id = house_id
        fragrance.name = name
        fragrance.description = request.form.get('description', '').strip() or None
        fragrance.notes_top = request.form.get('notes_top', '').strip() or None
        fragrance.notes_middle = request.form.get('notes_middle', '').strip() or None
        fragrance.notes_base = request.form.get('notes_base', '').strip() or None
        fragrance.release_year = request.form.get('release_year', type=int) or None
        fragrance.price_usd = request.form.get('price_usd', type=float) or None
        fragrance.size_oz = request.form.get('size_oz', type=float) or None
        fragrance.discontinued = request.form.get('discontinued') == 'on'

        db.session.commit()
        flash(f'Updated "{fragrance.name}".', 'success')
        return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance.id))

    return render_template('fragrances/form.html', fragrance=fragrance, houses=houses)


@fragrances_bp.route('/<int:fragrance_id>/delete', methods=['POST'])
def delete_fragrance(fragrance_id):
    """Delete a fragrance."""
    fragrance = Fragrance.query.get_or_404(fragrance_id)
    name = fragrance.name
    house_id = fragrance.house_id

    # Delete associated aliases
    Alias.query.filter_by(entity_type='fragrance', entity_id=fragrance_id).delete()

    db.session.delete(fragrance)
    db.session.commit()

    flash(f'Deleted "{name}".', 'success')
    return redirect(url_for('houses.view_house', house_id=house_id))


@fragrances_bp.route('/<int:fragrance_id>/aliases', methods=['POST'])
def add_alias(fragrance_id):
    """Add an alias to a fragrance."""
    fragrance = Fragrance.query.get_or_404(fragrance_id)
    alias_text = request.form.get('alias', '').strip()

    if not alias_text:
        flash('Alias cannot be empty.', 'error')
        return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance_id))

    # Check if alias exists
    existing = Alias.query.filter_by(alias=alias_text).first()
    if existing:
        flash(f'Alias "{alias_text}" is already in use.', 'error')
        return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance_id))

    alias = Alias(entity_type='fragrance', entity_id=fragrance_id, alias=alias_text)
    db.session.add(alias)
    db.session.commit()

    flash(f'Added alias "{alias_text}".', 'success')
    return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance_id))


@fragrances_bp.route('/<int:fragrance_id>/aliases/<int:alias_id>/delete', methods=['POST'])
def delete_alias(fragrance_id, alias_id):
    """Delete an alias."""
    alias = Alias.query.get_or_404(alias_id)
    if alias.entity_type != 'fragrance' or alias.entity_id != fragrance_id:
        flash('Invalid alias.', 'error')
        return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance_id))

    alias_text = alias.alias
    db.session.delete(alias)
    db.session.commit()

    flash(f'Deleted alias "{alias_text}".', 'success')
    return redirect(url_for('fragrances.view_fragrance', fragrance_id=fragrance_id))


@fragrances_bp.route('/export')
def export_csv():
    """Export all fragrances to CSV."""
    fragrances = Fragrance.query.join(CandleHouse).order_by(
        CandleHouse.name, Fragrance.name
    ).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow([
        'ID', 'House', 'Name', 'Description',
        'Top Notes', 'Middle Notes', 'Base Notes',
        'Release Year', 'Price (USD)', 'Size (oz)', 'Discontinued'
    ])

    # Data
    for f in fragrances:
        writer.writerow([
            f.id,
            f.house.name,
            f.name,
            f.description or '',
            f.notes_top or '',
            f.notes_middle or '',
            f.notes_base or '',
            f.release_year or '',
            f.price_usd or '',
            f.size_oz or '',
            'Yes' if f.discontinued else 'No'
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=fragrances.csv'}
    )
