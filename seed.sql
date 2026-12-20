SET search_path TO comite, public;

INSERT INTO cargo (nombre_cargo) VALUES
('Presidente'), ('Tesorero'), ('Secretario'), ('Socio')
ON CONFLICT DO NOTHING;

INSERT INTO socio (rut, nombre, apellido_p, apellido_m, telefono, direccion, correo, fecha_ingreso)
VALUES
('11.111.111-1', 'Ana',   'Pérez', 'Soto', '+56911111111', 'Calle Falsa 123', 'ana@ejemplo.cl',   '2024-01-01'),
('22.222.222-2', 'Bruno', 'Gómez', 'Díaz', '+56922222222', 'Av. Prueba 456',  'bruno@ejemplo.cl', '2024-01-01'),
('33.333.333-3', 'Carla', 'Rojas', 'Muñoz','+56933333333', 'Pasaje Demo 789', 'carla@ejemplo.cl', '2024-02-01')
ON CONFLICT DO NOTHING;

INSERT INTO socio_cargo (id_socio, id_cargo, fecha_inicio)
SELECT s.id_socio, c.id_cargo, '2024-01-01'
FROM socio s, cargo c
WHERE s.rut = '11.111.111-1'
  AND c.nombre_cargo = 'Presidente'
  AND NOT EXISTS (
    SELECT 1 FROM socio_cargo sc
    WHERE sc.id_socio = s.id_socio AND sc.id_cargo = c.id_cargo
  );

INSERT INTO cuota (id_socio, periodo, monto, fecha_vencimiento, estado)
SELECT s.id_socio, '2026-01', 1000, '2026-01-31', 'Pendiente'
FROM socio s
WHERE s.rut = '22.222.222-2'
  AND NOT EXISTS (
    SELECT 1 FROM cuota c2
    WHERE c2.id_socio = s.id_socio AND c2.periodo = '2026-01'
  );

INSERT INTO reunion (fecha_reunion, hora, ubicacion, tipo)
SELECT '2026-01-15', '19:00', 'Sede vecinal', 'Ordinaria'
WHERE NOT EXISTS (
  SELECT 1 FROM reunion WHERE fecha_reunion = '2026-01-15'
);

