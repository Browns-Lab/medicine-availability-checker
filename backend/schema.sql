-- ============================================================================
-- MEDICINE AVAILABILITY APP SCHEMA
-- Database: PostgreSQL
-- ============================================================================

-- Enable PostGIS if available (optional, commented out by default)
-- Uncomment the line below if your PostgreSQL server has the PostGIS extension installed.
-- CREATE EXTENSION IF NOT EXISTS postgis;

-- ============================================================================
-- 1. TABLES DEFINITIONS
-- ============================================================================

-- Table: pharmacies
CREATE TABLE IF NOT EXISTS pharmacies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    address TEXT,
    phone VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table: medicines
CREATE TABLE IF NOT EXISTS medicines (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    generic_name VARCHAR(255) NOT NULL,
    manufacturer VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table: inventory
-- Composite primary key on (pharmacy_id, medicine_id) to ensure uniqueness
CREATE TABLE IF NOT EXISTS inventory (
    pharmacy_id INTEGER REFERENCES pharmacies(id) ON DELETE CASCADE,
    medicine_id INTEGER REFERENCES medicines(id) ON DELETE CASCADE,
    stock_count INTEGER NOT NULL DEFAULT 0 CHECK (stock_count >= 0),
    last_updated TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (pharmacy_id, medicine_id)
);

-- ============================================================================
-- 2. INDEXING FOR FAST PROXIMITY QUERIES
-- ============================================================================

-- Option A: Standard PostgreSQL Geometric Index (No extensions required)
-- Creates a functional GIST index by constructing a native Point type.
-- This supports the K-Nearest Neighbors (KNN) distance operator (<->).
CREATE INDEX IF NOT EXISTS idx_pharmacies_coords_gist 
ON pharmacies USING gist (point(longitude, latitude));

-- Option B: PostGIS Spatial Index (If PostGIS is enabled)
-- Uncomment the index below if you have enabled PostGIS and want to use geography types.
-- CREATE INDEX IF NOT EXISTS idx_pharmacies_postgis_geog 
-- ON pharmacies USING gist (ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)::geography);

-- Option C: Standard B-Tree Indexes (Fallback for range/bounding-box queries)
CREATE INDEX IF NOT EXISTS idx_pharmacies_lat_lng_btree 
ON pharmacies (latitude, longitude);

-- ============================================================================
-- 3. SEED DUMMY DATA
-- ============================================================================

-- Seed: pharmacies (centered around New York City)
INSERT INTO pharmacies (name, latitude, longitude, address, phone) VALUES
('Midtown Pharmacy', 40.7505, -73.9880, '1293 Broadway, New York, NY 10001', '+1-212-555-0199'),
('Chelsea Apothecary', 40.7450, -73.9980, '245 8th Ave, New York, NY 10011', '+1-212-555-0244'),
('Upper East Side Chemists', 40.7710, -73.9590, '1460 2nd Ave, New York, NY 10021', '+1-212-555-0311'),
('SoHo Wellness Pharmacy', 40.7215, -74.0018, '462 Broadway, New York, NY 10013', '+1-212-555-0482'),
('Williamsburg Rx', 40.7163, -73.9598, '235 Bedford Ave, Brooklyn, NY 11211', '+1-718-555-0555')
ON CONFLICT DO NOTHING;

-- Seed: medicines
INSERT INTO medicines (name, generic_name, manufacturer) VALUES
('Amoxicillin', 'Amoxicillin', 'Sandoz'),
('Lipitor', 'Atorvastatin', 'Pfizer'),
('Ventolin HFA', 'Albuterol', 'GlaxoSmithKline'),
('Glucophage', 'Metformin', 'Bristol-Myers Squibb'),
('Advil', 'Ibuprofen', 'Wyeth (Pfizer)')
ON CONFLICT DO NOTHING;

-- Seed: inventory (link pharmacies and medicines with random stock counts)
-- Assigning stock to Midtown Pharmacy (ID: 1)
INSERT INTO inventory (pharmacy_id, medicine_id, stock_count, last_updated) VALUES
(1, 1, 45, CURRENT_TIMESTAMP - INTERVAL '2 hours'),
(1, 2, 12, CURRENT_TIMESTAMP - INTERVAL '1 hour'),
(1, 3, 0, CURRENT_TIMESTAMP), -- Out of stock
(1, 5, 80, CURRENT_TIMESTAMP - INTERVAL '5 hours')
ON CONFLICT (pharmacy_id, medicine_id) DO UPDATE 
SET stock_count = EXCLUDED.stock_count, last_updated = EXCLUDED.last_updated;

-- Assigning stock to Chelsea Apothecary (ID: 2)
INSERT INTO inventory (pharmacy_id, medicine_id, stock_count, last_updated) VALUES
(2, 1, 20, CURRENT_TIMESTAMP - INTERVAL '3 hours'),
(2, 3, 15, CURRENT_TIMESTAMP - INTERVAL '10 minutes'),
(2, 4, 30, CURRENT_TIMESTAMP - INTERVAL '12 hours'),
(2, 5, 50, CURRENT_TIMESTAMP - INTERVAL '1 day')
ON CONFLICT (pharmacy_id, medicine_id) DO UPDATE 
SET stock_count = EXCLUDED.stock_count, last_updated = EXCLUDED.last_updated;

-- Assigning stock to Upper East Side Chemists (ID: 3)
INSERT INTO inventory (pharmacy_id, medicine_id, stock_count, last_updated) VALUES
(3, 2, 25, CURRENT_TIMESTAMP - INTERVAL '4 hours'),
(3, 4, 10, CURRENT_TIMESTAMP - INTERVAL '6 hours'),
(3, 5, 120, CURRENT_TIMESTAMP - INTERVAL '30 minutes')
ON CONFLICT (pharmacy_id, medicine_id) DO UPDATE 
SET stock_count = EXCLUDED.stock_count, last_updated = EXCLUDED.last_updated;

-- Assigning stock to SoHo Wellness Pharmacy (ID: 4)
INSERT INTO inventory (pharmacy_id, medicine_id, stock_count, last_updated) VALUES
(4, 1, 60, CURRENT_TIMESTAMP - INTERVAL '1 hour'),
(4, 2, 8, CURRENT_TIMESTAMP - INTERVAL '8 hours'),
(4, 3, 22, CURRENT_TIMESTAMP - INTERVAL '2 hours'),
(4, 4, 45, CURRENT_TIMESTAMP - INTERVAL '4 hours')
ON CONFLICT (pharmacy_id, medicine_id) DO UPDATE 
SET stock_count = EXCLUDED.stock_count, last_updated = EXCLUDED.last_updated;

-- Assigning stock to Williamsburg Rx (ID: 5)
INSERT INTO inventory (pharmacy_id, medicine_id, stock_count, last_updated) VALUES
(5, 1, 15, CURRENT_TIMESTAMP - INTERVAL '30 minutes'),
(5, 3, 30, CURRENT_TIMESTAMP - INTERVAL '3 hours'),
(5, 5, 95, CURRENT_TIMESTAMP - INTERVAL '2 days')
ON CONFLICT (pharmacy_id, medicine_id) DO UPDATE 
SET stock_count = EXCLUDED.stock_count, last_updated = EXCLUDED.last_updated;


-- ============================================================================
-- 4. EXAMPLE PROXIMITY QUERIES FOR REFERENCE
-- ============================================================================

/*
-- EXAMPLE 1: Find 3 nearest pharmacies with stock for a specific medicine (e.g., Amoxicillin, ID: 1)
-- Using PostgreSQL native Point types and the KNN (<->) distance operator.
-- (Assumes client coordinate is SoHo area: Lat 40.7250, Lng -74.0000)

SELECT 
    p.id, 
    p.name, 
    p.address, 
    p.phone,
    p.latitude,
    p.longitude,
    i.stock_count,
    -- Distance approximation in meters (1 degree ~ 111,320 meters at the equator)
    (point(p.longitude, p.latitude) <-> point(-74.0000, 40.7250)) * 111320 AS distance_meters
FROM pharmacies p
JOIN inventory i ON p.id = i.pharmacy_id
WHERE i.medicine_id = 1 AND i.stock_count > 0
ORDER BY point(p.longitude, p.latitude) <-> point(-74.0000, 40.7250)
LIMIT 3;


-- EXAMPLE 2: Same query as above but using PostGIS geography functions for accurate spheroidal calculation
-- (Requires PostGIS extension enabled)

SELECT 
    p.id, 
    p.name, 
    p.address, 
    i.stock_count,
    ST_Distance(
        ST_SetSRID(ST_MakePoint(p.longitude, p.latitude), 4326)::geography,
        ST_SetSRID(ST_MakePoint(-74.0000, 40.7250), 4326)::geography
    ) AS distance_meters
FROM pharmacies p
JOIN inventory i ON p.id = i.pharmacy_id
WHERE i.medicine_id = 1 AND i.stock_count > 0
ORDER BY ST_SetSRID(ST_MakePoint(p.longitude, p.latitude), 4326)::geography <-> ST_SetSRID(ST_MakePoint(-74.0000, 40.7250), 4326)::geography
LIMIT 3;
*/
