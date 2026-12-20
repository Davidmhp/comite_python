DO $$
BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'presidente') THEN
    CREATE ROLE presidente WITH LOGIN PASSWORD 'presi123';
  END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'tesorero') THEN
    CREATE ROLE tesorero WITH LOGIN PASSWORD 'teso123';
  END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'secretario') THEN
    CREATE ROLE secretario WITH LOGIN PASSWORD 'secre123';
  END IF;
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'socio_basico') THEN
    CREATE ROLE socio_basico WITH LOGIN PASSWORD 'socio123';
  END IF;
END
$$;

