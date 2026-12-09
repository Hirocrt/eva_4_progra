-- =====================================================
-- BASE DE DATOS: VIAJES AVENTURA
-- =====================================================

-- Limpieza (por si hay que volver a ejecutar el script)
DROP TABLE reservas CASCADE CONSTRAINTS;
DROP TABLE paquete_destino CASCADE CONSTRAINTS;
DROP TABLE paquetes CASCADE CONSTRAINTS;
DROP TABLE destinos CASCADE CONSTRAINTS;
DROP TABLE usuarios CASCADE CONSTRAINTS;

-- =====================================================
-- TABLA USUARIOS (Cliente y Administrador)
-- =====================================================
CREATE TABLE usuarios (
    id_usuario      NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre          VARCHAR2(100) NOT NULL,
    correo          VARCHAR2(100) NOT NULL,
    contrasena_hash VARCHAR2(100) NOT NULL,
    rol             VARCHAR2(20)  DEFAULT 'CLIENTE' NOT NULL,
    telefono        VARCHAR2(20),
    documento       VARCHAR2(20),
    cargo           VARCHAR2(50),
    CONSTRAINT uq_usuarios_correo UNIQUE (correo),
    CONSTRAINT ck_usuarios_rol CHECK (rol IN ('CLIENTE', 'ADMINISTRADOR'))
);

-- =====================================================
-- TABLA DESTINOS
-- =====================================================
CREATE TABLE destinos (
    id_destino  NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre      VARCHAR2(100) NOT NULL,
    pais        VARCHAR2(60)  NOT NULL,
    descripcion VARCHAR2(300),
    costo_base  NUMBER(10,2)  NOT NULL,
    CONSTRAINT ck_destinos_costo CHECK (costo_base >= 0)
);

-- =====================================================
-- TABLA PAQUETES
-- =====================================================
CREATE TABLE paquetes (
    id_paquete        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre            VARCHAR2(100) NOT NULL,
    fecha_inicio      DATE          NOT NULL,
    fecha_fin         DATE          NOT NULL,
    cupos_disponibles NUMBER(4)     NOT NULL,
    costo_por_persona NUMBER(10,2)  NOT NULL,
    CONSTRAINT ck_paquetes_fechas CHECK (fecha_fin >= fecha_inicio),
    CONSTRAINT ck_paquetes_cupos  CHECK (cupos_disponibles >= 0),
    CONSTRAINT ck_paquetes_costo  CHECK (costo_por_persona >= 0)
);

-- =====================================================
-- TABLA INTERMEDIA PAQUETE_DESTINO (un paquete incluye varios destinos)
-- =====================================================
CREATE TABLE paquete_destino (
    id_paquete NUMBER NOT NULL,
    id_destino NUMBER NOT NULL,
    CONSTRAINT pk_paquete_destino PRIMARY KEY (id_paquete, id_destino),
    CONSTRAINT fk_pd_paquete FOREIGN KEY (id_paquete)
        REFERENCES paquetes (id_paquete) ON DELETE CASCADE,
    CONSTRAINT fk_pd_destino FOREIGN KEY (id_destino)
        REFERENCES destinos (id_destino)
);

-- =====================================================
-- TABLA RESERVAS
-- =====================================================
CREATE TABLE reservas (
    id_reserva        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_usuario        NUMBER       NOT NULL,
    id_paquete        NUMBER       NOT NULL,
    fecha_reserva     DATE         DEFAULT SYSDATE NOT NULL,
    cantidad_personas NUMBER(3)    NOT NULL,
    estado            VARCHAR2(20) DEFAULT 'PENDIENTE' NOT NULL,
    costo_total       NUMBER(12,2) NOT NULL,
    CONSTRAINT fk_reservas_usuario FOREIGN KEY (id_usuario)
        REFERENCES usuarios (id_usuario),
    CONSTRAINT fk_reservas_paquete FOREIGN KEY (id_paquete)
        REFERENCES paquetes (id_paquete),
    CONSTRAINT ck_reservas_personas CHECK (cantidad_personas > 0),
    CONSTRAINT ck_reservas_estado CHECK (estado IN ('PENDIENTE', 'CONFIRMADA', 'CANCELADA'))
);

CREATE INDEX idx_reservas_usuario ON reservas (id_usuario);

-- =====================================================
-- DATOS DE PRUEBA
-- =====================================================
INSERT INTO destinos (nombre, pais, descripcion, costo_base)
VALUES ('Torres del Paine', 'Chile', 'Trekking y paisajes patagónicos', 120000);
INSERT INTO destinos (nombre, pais, descripcion, costo_base)
VALUES ('Machu Picchu', 'Perú', 'Ciudadela inca y Valle Sagrado', 180000);
INSERT INTO destinos (nombre, pais, descripcion, costo_base)
VALUES ('Bariloche', 'Argentina', 'Lagos, montañas y chocolate', 90000);
INSERT INTO destinos (nombre, pais, descripcion, costo_base)
VALUES ('Isla de Pascua', 'Chile', 'Moáis y cultura rapa nui', 250000);
