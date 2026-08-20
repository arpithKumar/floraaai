CREATE TABLE users (
                       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                       email VARCHAR(255) NOT NULL UNIQUE,
                       password_hash VARCHAR(255) NOT NULL,
                       data_sharing_consent BOOLEAN NOT NULL DEFAULT FALSE,
                       created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                       updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE diseases (
                          code VARCHAR(100) PRIMARY KEY,
                          display_name VARCHAR(255) NOT NULL,
                          description TEXT NOT NULL,
                          treatment_md TEXT NOT NULL,
                          materials_md TEXT NOT NULL,
                          prevention_md TEXT NOT NULL,
                          created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                          updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE plants (
                        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                        user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                        nickname VARCHAR(255) NOT NULL,
                        species VARCHAR(255),
                        created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
                        updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_plants_user_id ON plants(user_id);

CREATE TABLE scans (
                       id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                       user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                       plant_id UUID REFERENCES plants(id) ON DELETE SET NULL,
                       image_object_key VARCHAR(512) NOT NULL,
                       disease_code VARCHAR(100) NOT NULL REFERENCES diseases(code),
                       confidence DOUBLE PRECISION NOT NULL,
                       severity VARCHAR(20) NOT NULL CHECK (severity IN ('HEALTHY', 'MILD', 'SEVERE')),
                       created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_scans_user_id ON scans(user_id);
CREATE INDEX idx_scans_plant_id ON scans(plant_id);