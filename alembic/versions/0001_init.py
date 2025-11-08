from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geography


# revision identifiers
revision = '0001_init'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'user',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=120), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True),
        sa.Column('location', Geography(geometry_type='POINT', srid=4326), nullable=True),
    )


    op.create_table(
        'event',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('start_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_time', sa.DateTime(timezone=True), nullable=False),
        sa.Column('total_tickets', sa.Integer(), nullable=False),
        sa.Column('venue_address', sa.String(length=255), nullable=False),
        sa.Column('venue_location', Geography(geometry_type='POINT', srid=4326), nullable=False),
    )
    op.create_index('idx_event_location', 'event', ['venue_location'], postgresql_using='gist')

    op.create_table(
        'ticket',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('user.id', ondelete='CASCADE'), nullable=False),
        sa.Column('event_id', sa.Integer(), sa.ForeignKey('event.id', ondelete='CASCADE'), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='reserved'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_ticket_event_status', 'ticket', ['event_id', 'status'])


def downgrade() -> None:
    op.drop_index('ix_ticket_event_status', table_name='ticket')
    op.drop_table('ticket')
    op.drop_index('idx_event_location', table_name='event')
    op.drop_table('event')
    op.drop_table('user')