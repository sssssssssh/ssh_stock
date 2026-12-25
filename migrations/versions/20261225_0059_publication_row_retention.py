"""Allow controlled terminal staging-row purge on data_publication_row.

Revision ID: 0059_publication_row_retention
Revises: 0058_data_publication
Create Date: 2026-12-25
"""

from alembic import op

revision = "0059_publication_row_retention"
down_revision = "0058_data_publication"
branch_labels = None
depends_on = None


def upgrade():
    # Keep data_publication, data_publication_preimage, data_publication_source,
    # and data_publication_scope permanently immutable once non-PREPARING.
    # For data_publication_row, allow DELETE ONLY for terminal (PUBLISHED/ABORTED)
    # publications when the transaction explicitly sets the session-local purge GUC.
    op.execute("""
    CREATE OR REPLACE FUNCTION protect_data_publication_evidence()
    RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE root uuid; current_state text;
    BEGIN
      IF TG_TABLE_NAME = 'data_publication' THEN
        IF OLD.state <> 'PREPARING' THEN
          RAISE EXCEPTION 'PUBLICATION_IMMUTABLE' USING ERRCODE = '23514';
        END IF;
      ELSE
        root := CASE WHEN TG_OP = 'DELETE' THEN OLD.publication_id ELSE NEW.publication_id END;
        SELECT state INTO current_state FROM data_publication WHERE job_id = root FOR KEY SHARE;
        IF current_state IS DISTINCT FROM 'PREPARING' THEN
          IF TG_TABLE_NAME = 'data_publication_row'
             AND TG_OP = 'DELETE'
             AND current_state IN ('PUBLISHED', 'ABORTED')
             AND current_setting('ssh_stock.publication_row_purge_authorized', true) = 'on' THEN
            RETURN OLD;
          END IF;
          RAISE EXCEPTION 'PUBLICATION_EVIDENCE_IMMUTABLE' USING ERRCODE = '23514';
        END IF;
      END IF;
      IF TG_OP = 'DELETE' THEN RETURN OLD; ELSE RETURN NEW; END IF;
    END $$;
    """)


def downgrade():
    op.execute("""
    CREATE OR REPLACE FUNCTION protect_data_publication_evidence()
    RETURNS trigger LANGUAGE plpgsql AS $$
    DECLARE root uuid; current_state text;
    BEGIN
      IF TG_TABLE_NAME = 'data_publication' THEN
        IF OLD.state <> 'PREPARING' THEN
          RAISE EXCEPTION 'PUBLICATION_IMMUTABLE' USING ERRCODE = '23514';
        END IF;
      ELSE
        root := CASE WHEN TG_OP = 'DELETE' THEN OLD.publication_id ELSE NEW.publication_id END;
        SELECT state INTO current_state FROM data_publication WHERE job_id = root FOR KEY SHARE;
        IF current_state IS DISTINCT FROM 'PREPARING' THEN
          RAISE EXCEPTION 'PUBLICATION_EVIDENCE_IMMUTABLE' USING ERRCODE = '23514';
        END IF;
      END IF;
      IF TG_OP = 'DELETE' THEN RETURN OLD; ELSE RETURN NEW; END IF;
    END $$;
    """)
