--
-- PostgreSQL database dump
--


-- Dumped from database version 18.6 (Ubuntu 18.6-0ubuntu0.26.04.1)
-- Dumped by pg_dump version 18.6 (Ubuntu 18.6-0ubuntu0.26.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: comite; Type: SCHEMA; Schema: -; Owner: -
--

CREATE SCHEMA IF NOT EXISTS comite;


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: acta; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.acta (
    id_acta smallint NOT NULL,
    detalles text,
    fecha_redaccion date,
    id_reunion smallint NOT NULL
);


--
-- Name: acta_id_acta_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.acta ALTER COLUMN id_acta ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.acta_id_acta_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: asistencia; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.asistencia (
    id_asistencia smallint NOT NULL,
    estado character varying(50),
    id_socio smallint NOT NULL,
    id_reunion smallint NOT NULL
);


--
-- Name: asistencia_id_asistencia_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.asistencia ALTER COLUMN id_asistencia ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.asistencia_id_asistencia_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: cargo; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.cargo (
    id_cargo smallint NOT NULL,
    nombre_cargo character varying(50) NOT NULL
);


--
-- Name: cargo_id_cargo_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.cargo ALTER COLUMN id_cargo ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.cargo_id_cargo_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: cuota; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.cuota (
    id_cuota smallint NOT NULL,
    periodo character varying(20),
    monto numeric(12,2) NOT NULL,
    fecha_vencimiento date,
    estado character varying(50),
    id_socio smallint NOT NULL,
    CONSTRAINT ck_cuota_periodo CHECK (((periodo)::text ~ '^[0-9]{4}-(0[1-9]|1[0-2])$'::text))
);


--
-- Name: cuota_id_cuota_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.cuota ALTER COLUMN id_cuota ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.cuota_id_cuota_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: gasto; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.gasto (
    id_gasto smallint NOT NULL,
    descripcion character varying(200),
    monto numeric(12,2) NOT NULL,
    fecha date,
    categoria character varying(50)
);


--
-- Name: gasto_id_gasto_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.gasto ALTER COLUMN id_gasto ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.gasto_id_gasto_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: reunion; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.reunion (
    id_reunion smallint NOT NULL,
    fecha_reunion date NOT NULL,
    hora time without time zone,
    ubicacion character varying(100),
    tipo character varying(50)
);


--
-- Name: reunion_id_reunion_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.reunion ALTER COLUMN id_reunion ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.reunion_id_reunion_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: socio; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.socio (
    id_socio smallint NOT NULL,
    nombre character varying(50) NOT NULL,
    rut character varying(12) NOT NULL,
    apellido_p character varying(50) NOT NULL,
    apellido_m character varying(50),
    telefono character varying(20),
    direccion character varying(100),
    correo character varying(100),
    fecha_ingreso date NOT NULL,
    fecha_salida date
);


--
-- Name: socio_cargo; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.socio_cargo (
    id_socio_cargo smallint NOT NULL,
    fecha_inicio date NOT NULL,
    fecha_fin date,
    id_socio smallint NOT NULL,
    id_cargo smallint NOT NULL
);


--
-- Name: socio_cargo_id_socio_cargo_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.socio_cargo ALTER COLUMN id_socio_cargo ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.socio_cargo_id_socio_cargo_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: socio_id_socio_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.socio ALTER COLUMN id_socio ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.socio_id_socio_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: tesoreria; Type: TABLE; Schema: comite; Owner: -
--

CREATE TABLE comite.tesoreria (
    id_tesoreria smallint NOT NULL,
    tipo_movimiento character varying(20) NOT NULL,
    monto numeric(12,2) NOT NULL,
    fecha date DEFAULT CURRENT_DATE NOT NULL,
    descripcion character varying(200),
    id_cuota smallint,
    id_gasto smallint,
    CONSTRAINT tesoreria_monto_check CHECK ((monto > (0)::numeric)),
    CONSTRAINT tesoreria_tipo_movimiento_check CHECK (((tipo_movimiento)::text = ANY ((ARRAY['Ingreso'::character varying, 'Egreso'::character varying])::text[])))
);


--
-- Name: tesoreria_id_tesoreria_seq; Type: SEQUENCE; Schema: comite; Owner: -
--

ALTER TABLE comite.tesoreria ALTER COLUMN id_tesoreria ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME comite.tesoreria_id_tesoreria_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: acta acta_id_reunion_key; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.acta
    ADD CONSTRAINT acta_id_reunion_key UNIQUE (id_reunion);


--
-- Name: acta acta_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.acta
    ADD CONSTRAINT acta_pkey PRIMARY KEY (id_acta);


--
-- Name: asistencia asistencia_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.asistencia
    ADD CONSTRAINT asistencia_pkey PRIMARY KEY (id_asistencia);


--
-- Name: cargo cargo_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.cargo
    ADD CONSTRAINT cargo_pkey PRIMARY KEY (id_cargo);


--
-- Name: cuota cuota_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.cuota
    ADD CONSTRAINT cuota_pkey PRIMARY KEY (id_cuota);


--
-- Name: gasto gasto_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.gasto
    ADD CONSTRAINT gasto_pkey PRIMARY KEY (id_gasto);


--
-- Name: reunion reunion_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.reunion
    ADD CONSTRAINT reunion_pkey PRIMARY KEY (id_reunion);


--
-- Name: socio_cargo socio_cargo_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.socio_cargo
    ADD CONSTRAINT socio_cargo_pkey PRIMARY KEY (id_socio_cargo);


--
-- Name: socio socio_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.socio
    ADD CONSTRAINT socio_pkey PRIMARY KEY (id_socio);


--
-- Name: socio socio_rut_key; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.socio
    ADD CONSTRAINT socio_rut_key UNIQUE (rut);


--
-- Name: tesoreria tesoreria_id_cuota_key; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.tesoreria
    ADD CONSTRAINT tesoreria_id_cuota_key UNIQUE (id_cuota);


--
-- Name: tesoreria tesoreria_id_gasto_key; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.tesoreria
    ADD CONSTRAINT tesoreria_id_gasto_key UNIQUE (id_gasto);


--
-- Name: tesoreria tesoreria_pkey; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.tesoreria
    ADD CONSTRAINT tesoreria_pkey PRIMARY KEY (id_tesoreria);


--
-- Name: cuota uq_cuota_socio_periodo; Type: CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.cuota
    ADD CONSTRAINT uq_cuota_socio_periodo UNIQUE (id_socio, periodo);


--
-- Name: acta fk_acta_reunion; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.acta
    ADD CONSTRAINT fk_acta_reunion FOREIGN KEY (id_reunion) REFERENCES comite.reunion(id_reunion) ON DELETE CASCADE;


--
-- Name: asistencia fk_asistencia_reunion; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.asistencia
    ADD CONSTRAINT fk_asistencia_reunion FOREIGN KEY (id_reunion) REFERENCES comite.reunion(id_reunion) ON DELETE CASCADE;


--
-- Name: asistencia fk_asistencia_socio; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.asistencia
    ADD CONSTRAINT fk_asistencia_socio FOREIGN KEY (id_socio) REFERENCES comite.socio(id_socio) ON DELETE CASCADE;


--
-- Name: cuota fk_cuota_socio; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.cuota
    ADD CONSTRAINT fk_cuota_socio FOREIGN KEY (id_socio) REFERENCES comite.socio(id_socio) ON DELETE CASCADE;


--
-- Name: socio_cargo fk_socio_cargo_cargo; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.socio_cargo
    ADD CONSTRAINT fk_socio_cargo_cargo FOREIGN KEY (id_cargo) REFERENCES comite.cargo(id_cargo) ON DELETE CASCADE;


--
-- Name: socio_cargo fk_socio_cargo_socio; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.socio_cargo
    ADD CONSTRAINT fk_socio_cargo_socio FOREIGN KEY (id_socio) REFERENCES comite.socio(id_socio) ON DELETE CASCADE;


--
-- Name: tesoreria fk_tesoreria_cuota; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.tesoreria
    ADD CONSTRAINT fk_tesoreria_cuota FOREIGN KEY (id_cuota) REFERENCES comite.cuota(id_cuota) ON DELETE SET NULL;


--
-- Name: tesoreria fk_tesoreria_gasto; Type: FK CONSTRAINT; Schema: comite; Owner: -
--

ALTER TABLE ONLY comite.tesoreria
    ADD CONSTRAINT fk_tesoreria_gasto FOREIGN KEY (id_gasto) REFERENCES comite.gasto(id_gasto) ON DELETE SET NULL;


--
-- PostgreSQL database dump complete
--


