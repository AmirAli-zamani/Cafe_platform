-- PostgreSQL initialization script for Cafe Platform

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_reservation_date_time ON reservations_reservation (reservation_date, reservation_time);
CREATE INDEX IF NOT EXISTS idx_reservation_status ON reservations_reservation (status);
CREATE INDEX IF NOT EXISTS idx_payment_status ON payments_payment (status);
CREATE INDEX IF NOT EXISTS idx_menu_item_available ON menu_menuitem (is_available);
CREATE INDEX IF NOT EXISTS idx_table_status ON cafes_table (status);

-- Create partial indexes for common queries
CREATE INDEX IF NOT EXISTS idx_active_cafes ON cafes_cafe (is_active) WHERE is_active = true;
CREATE INDEX IF NOT EXISTS idx_active_tables ON cafes_table (is_active) WHERE is_active = true;
CREATE INDEX IF NOT EXISTS idx_available_menu_items ON menu_menuitem (is_available, is_active) WHERE is_available = true;

-- Create trigram indexes for search
CREATE INDEX IF NOT EXISTS idx_menu_item_name_trgm ON menu_menuitem USING gin (name gin_trgm_ops);
CREATE INDEX IF NOT EXISTS idx_menu_item_description_trgm ON menu_menuitem USING gin (description gin_trgm_ops);

-- Create function for updating updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_cafe_updated_at BEFORE UPDATE ON cafes_cafe FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_menu_item_updated_at BEFORE UPDATE ON menu_menuitem FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
CREATE TRIGGER update_reservation_updated_at BEFORE UPDATE ON reservations_reservation FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();