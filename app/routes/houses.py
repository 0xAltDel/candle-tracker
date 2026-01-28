import csv
import io
from flask import Blueprint, render_template, request, redirect, url_for, flash, Response
from app.models import db, CandleHouse, Fragrance, Alias, SocialScore
from sqlalchemy import desc

houses_bp = Blueprint('houses', __name__)

PRICE_TIERS = ['budget', 'mid', 'premium', 'luxury']


@houses_bp.route('/')
def list_houses():
    """List all candle houses with filtering."""
    # Get filter parameters
    search = request.args.get('search', '').strip()
    price_tier = request.args.get('price_tier', '')
    country = request.args.get('country', '')
    sort_by = request.args.get('sort', 'name')
    order = request.args.get('order', 'asc')

    # Build query
    query = CandleHouse.query

    if search:
        query = query.filter(CandleHouse.name.ilike(f'%{search}%'))
    if price_tier:
        query = query.filter(CandleHouse.price_tier == price_tier)
    if country:
        query = query.filter(CandleHouse.country == country)

    # Sorting
    sort_column = getattr(CandleHouse, sort_by, CandleHouse.name)
    if order == 'desc':
        sort_column = desc(sort_column)
    query = query.order_by(sort_column)

    houses = query.all()

    # Get unique countries for filter dropdown
    countries = db.session.query(CandleHouse.country).filter(
        CandleHouse.country.isnot(None),
        CandleHouse.country != ''
    ).distinct().order_by(CandleHouse.country).all()
    countries = [c[0] for c in countries]

    return render_template('houses/list.html',
                           houses=houses,
                           price_tiers=PRICE_TIERS,
                           countries=countries,
                           current_filters={
                               'search': search,
                               'price_tier': price_tier,
                               'country': country,
                               'sort': sort_by,
                               'order': order
                           })


@houses_bp.route('/new', methods=['GET', 'POST'])
def create_house():
    """Create a new candle house."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('Name is required.', 'error')
            return render_template('houses/form.html', house=None, price_tiers=PRICE_TIERS)

        # Check if exists
        if CandleHouse.query.filter_by(name=name).first():
            flash(f'A house named "{name}" already exists.', 'error')
            return render_template('houses/form.html', house=None, price_tiers=PRICE_TIERS)

        house = CandleHouse(
            name=name,
            website=request.form.get('website', '').strip() or None,
            country=request.form.get('country', '').strip() or None,
            price_tier=request.form.get('price_tier') or None,
            notes=request.form.get('notes', '').strip() or None
        )
        db.session.add(house)
        db.session.commit()

        flash(f'Created "{house.name}".', 'success')
        return redirect(url_for('houses.view_house', house_id=house.id))

    return render_template('houses/form.html', house=None, price_tiers=PRICE_TIERS)


@houses_bp.route('/<int:house_id>')
def view_house(house_id):
    """View a single candle house with its fragrances."""
    house = CandleHouse.query.get_or_404(house_id)
    fragrances = house.fragrances.order_by(Fragrance.name).all()

    # Get aliases
    aliases = Alias.query.filter_by(entity_type='house', entity_id=house_id).all()

    # Get latest social score
    latest_score = SocialScore.query.filter_by(
        entity_type='house',
        entity_id=house_id
    ).order_by(desc(SocialScore.score_date)).first()

    # Get score history for chart
    score_history = SocialScore.query.filter_by(
        entity_type='house',
        entity_id=house_id
    ).order_by(SocialScore.score_date).limit(52).all()  # Last year

    return render_template('houses/detail.html',
                           house=house,
                           fragrances=fragrances,
                           aliases=aliases,
                           latest_score=latest_score,
                           score_history=score_history)


@houses_bp.route('/<int:house_id>/edit', methods=['GET', 'POST'])
def edit_house(house_id):
    """Edit a candle house."""
    house = CandleHouse.query.get_or_404(house_id)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('Name is required.', 'error')
            return render_template('houses/form.html', house=house, price_tiers=PRICE_TIERS)

        # Check for duplicate name (excluding current)
        existing = CandleHouse.query.filter(
            CandleHouse.name == name,
            CandleHouse.id != house_id
        ).first()
        if existing:
            flash(f'A house named "{name}" already exists.', 'error')
            return render_template('houses/form.html', house=house, price_tiers=PRICE_TIERS)

        house.name = name
        house.website = request.form.get('website', '').strip() or None
        house.country = request.form.get('country', '').strip() or None
        house.price_tier = request.form.get('price_tier') or None
        house.notes = request.form.get('notes', '').strip() or None

        db.session.commit()
        flash(f'Updated "{house.name}".', 'success')
        return redirect(url_for('houses.view_house', house_id=house.id))

    return render_template('houses/form.html', house=house, price_tiers=PRICE_TIERS)


@houses_bp.route('/<int:house_id>/delete', methods=['POST'])
def delete_house(house_id):
    """Delete a candle house."""
    house = CandleHouse.query.get_or_404(house_id)
    name = house.name

    # Delete associated aliases
    Alias.query.filter_by(entity_type='house', entity_id=house_id).delete()

    db.session.delete(house)
    db.session.commit()

    flash(f'Deleted "{name}".', 'success')
    return redirect(url_for('houses.list_houses'))


@houses_bp.route('/<int:house_id>/aliases', methods=['POST'])
def add_alias(house_id):
    """Add an alias to a house."""
    house = CandleHouse.query.get_or_404(house_id)
    alias_text = request.form.get('alias', '').strip()

    if not alias_text:
        flash('Alias cannot be empty.', 'error')
        return redirect(url_for('houses.view_house', house_id=house_id))

    # Check if alias exists
    existing = Alias.query.filter_by(alias=alias_text).first()
    if existing:
        flash(f'Alias "{alias_text}" is already in use.', 'error')
        return redirect(url_for('houses.view_house', house_id=house_id))

    alias = Alias(entity_type='house', entity_id=house_id, alias=alias_text)
    db.session.add(alias)
    db.session.commit()

    flash(f'Added alias "{alias_text}".', 'success')
    return redirect(url_for('houses.view_house', house_id=house_id))


@houses_bp.route('/<int:house_id>/aliases/<int:alias_id>/delete', methods=['POST'])
def delete_alias(house_id, alias_id):
    """Delete an alias."""
    alias = Alias.query.get_or_404(alias_id)
    if alias.entity_type != 'house' or alias.entity_id != house_id:
        flash('Invalid alias.', 'error')
        return redirect(url_for('houses.view_house', house_id=house_id))

    alias_text = alias.alias
    db.session.delete(alias)
    db.session.commit()

    flash(f'Deleted alias "{alias_text}".', 'success')
    return redirect(url_for('houses.view_house', house_id=house_id))


@houses_bp.route('/export')
def export_csv():
    """Export all houses to CSV."""
    houses = CandleHouse.query.order_by(CandleHouse.name).all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Header
    writer.writerow(['ID', 'Name', 'Website', 'Country', 'Price Tier', 'Notes', 'Fragrance Count'])

    # Data
    for house in houses:
        writer.writerow([
            house.id,
            house.name,
            house.website or '',
            house.country or '',
            house.price_tier or '',
            house.notes or '',
            house.fragrances.count()
        ])

    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=candle_houses.csv'}
    )
