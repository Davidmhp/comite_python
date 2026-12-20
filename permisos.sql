-- =========================================================
-- PERMISOS POR ROL (mínimo privilegio)
-- =========================================================

-- Presidente: control total sobre todo el esquema
GRANT USAGE ON SCHEMA comite TO presidente;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA comite TO presidente;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA comite TO presidente;
ALTER DEFAULT PRIVILEGES IN SCHEMA comite
    GRANT ALL PRIVILEGES ON TABLES TO presidente;
ALTER DEFAULT PRIVILEGES IN SCHEMA comite
    GRANT ALL PRIVILEGES ON SEQUENCES TO presidente;

-- Tesorero: gestión financiera
GRANT USAGE ON SCHEMA comite TO tesorero;
GRANT ALL PRIVILEGES ON TABLE comite.Cuota, comite.Tesoreria, comite.Gasto TO tesorero;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA comite TO tesorero;
GRANT SELECT ON TABLE comite.Socio TO tesorero;

-- Secretario: socios, reuniones y actas.
-- Necesita SELECT en Tesoreria para verificar pagos antes de inactivar un socio.
GRANT USAGE ON SCHEMA comite TO secretario;
GRANT ALL PRIVILEGES ON TABLE
    comite.Socio, comite.Reunion, comite.Asistencia, comite.Acta,
    comite.Cargo, comite.socio_cargo
    TO secretario;
GRANT SELECT ON TABLE comite.Tesoreria TO secretario;
GRANT SELECT ON TABLE comite.Cuota TO secretario;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA comite TO secretario;

-- Socio básico: solo lectura de lo que necesita
GRANT USAGE ON SCHEMA comite TO socio_basico;
GRANT SELECT ON TABLE
    comite.Socio, comite.Cuota, comite.Reunion,
    comite.Asistencia, comite.Acta
    TO socio_basico;

