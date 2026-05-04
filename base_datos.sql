CREATE DATABASE IF NOT EXISTS cantabra_db;
USE cantabra_db;

CREATE TABLE IF NOT EXISTS proveedores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    contacto VARCHAR(100),
    email VARCHAR(100),
    telefono VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    codigo VARCHAR(20) UNIQUE NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    descripcion TEXT,
    categoria VARCHAR(50),
    proveedor_id INT,
    precio_compra DECIMAL(10,2) DEFAULT 0,
    precio_venta DECIMAL(10,2) DEFAULT 0,
    stock INT DEFAULT 0,
    stock_minimo INT DEFAULT 5,
    fecha_ingreso DATE,
    FOREIGN KEY (proveedor_id) REFERENCES proveedores(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(100),
    telefono VARCHAR(20),
    direccion TEXT
);

CREATE TABLE IF NOT EXISTS pedidos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    numero_pedido VARCHAR(20) UNIQUE NOT NULL,
    cliente_id INT,
    fecha_pedido DATE NOT NULL,
    fecha_envio DATE,
    estado ENUM('pendiente','procesando','enviado','entregado','cancelado') DEFAULT 'pendiente',
    total DECIMAL(10,2) DEFAULT 0,
    notas TEXT,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS detalle_pedido (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pedido_id INT NOT NULL,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
    FOREIGN KEY (producto_id) REFERENCES productos(id) ON DELETE CASCADE
);

-- Proveedores de prueba
INSERT INTO proveedores (nombre, contacto, email, telefono) VALUES
('Distribuidora Norte S.A.', 'Carlos Ruiz', 'carlos@dnorte.com', '555-0101'),
('Importaciones del Sur', 'María López', 'maria@idsur.com', '555-0202'),
('Grupo Comercial Este', 'Pedro Sánchez', 'pedro@gceste.com', '555-0303'),
('Suministros Globales', 'Ana Torres', 'ana@sglobales.com', '555-0404'),
('Proveedora Central', 'Luis Gómez', 'luis@pcentral.com', '555-0505');

-- Clientes de prueba
INSERT INTO clientes (nombre, email, telefono, direccion) VALUES
('Tech Solutions SRL', 'compras@techsol.com', '555-1001', 'Av. Innovación 123'),
('Comercial Andina', 'pedidos@candina.com', '555-1002', 'Calle Comercio 456'),
('Distribuidora Rápida', 'info@distrápida.com', '555-1003', 'Jr. Veloz 789'),
('Mega Tienda Online', 'ventas@megatop.com', '555-1004', 'Av. Digital 321'),
('Grupo Import Export', 'gestion@importex.com', '555-1005', 'Blvd. Global 654'),
('Almacenes Centrales', 'almacen@alcentral.com', '555-1006', 'Calle Depósito 987'),
('Retail Express', 'compras@retailex.com', '555-1007', 'Av. Comercio 147'),
('Servicios Integrales', 'admin@servint.com', '555-1008', 'Jr. Integral 258');

-- Productos de prueba (catálogo WEB-Cántabra)
INSERT INTO productos (codigo, nombre, descripcion, categoria, proveedor_id, precio_compra, precio_venta, stock, stock_minimo, fecha_ingreso) VALUES
('PRD-001','Monitor LED 24"','Monitor Full HD 1080p IPS','Electrónica',1,180.00,259.99,25,5,CURDATE()),
('PRD-002','Teclado Mecánico','Teclado gaming RGB switches azules','Periféricos',1,55.00,89.99,40,8,CURDATE()),
('PRD-003','Mouse Inalámbrico','Mouse ergonómico 2.4GHz 1600 DPI','Periféricos',1,22.00,39.99,60,10,CURDATE()),
('PRD-004','Auriculares Bluetooth','Auriculares over-ear cancelación de ruido','Audio',2,75.00,129.99,30,5,CURDATE()),
('PRD-005','Webcam HD','Cámara web 1080p con micrófono','Periféricos',2,40.00,69.99,20,5,CURDATE()),
('PRD-006','Hub USB-C 7 en 1','Hub multipuerto compatible MacBook/PC','Accesorios',2,28.00,49.99,50,10,CURDATE()),
('PRD-007','SSD 1TB','Disco sólido SATA III 560MB/s','Almacenamiento',3,65.00,109.99,35,8,CURDATE()),
('PRD-008','RAM 16GB DDR4','Memoria RAM 3200MHz CL16','Componentes',3,48.00,79.99,28,5,CURDATE()),
('PRD-009','Impresora Multifunción','Impresora laser color WiFi','Impresión',3,195.00,289.99,12,3,CURDATE()),
('PRD-010','Router WiFi 6','Router dual band AX3000','Redes',4,85.00,149.99,18,4,CURDATE()),
('PRD-011','Switch 8 puertos','Switch gigabit no administrado','Redes',4,35.00,59.99,22,5,CURDATE()),
('PRD-012','Cable HDMI 2.0 2m','Cable 4K HDR alta velocidad','Cables',4,8.00,14.99,100,20,CURDATE()),
('PRD-013','Silla Ergonómica','Silla de oficina con soporte lumbar','Mobiliario',5,210.00,349.99,8,2,CURDATE()),
('PRD-014','Lámpara LED Escritorio','Lámpara articulada con USB carga','Iluminación',5,18.00,34.99,45,10,CURDATE()),
('PRD-015','Soporte Monitor','Soporte ajustable para monitor','Accesorios',5,25.00,44.99,30,6,CURDATE()),
('PRD-016','Tablet 10"','Tablet Android 10 pulgadas 64GB','Tablets',1,155.00,229.99,15,3,CURDATE()),
('PRD-017','Power Bank 20000mAh','Cargador portátil carga rápida 65W','Energía',2,32.00,54.99,40,8,CURDATE()),
('PRD-018','Funda Laptop 15"','Funda neopreno impermeable','Accesorios',3,12.00,22.99,70,15,CURDATE()),
('PRD-019','Projector HD','Proyector portátil 3500 lúmenes','Video',4,220.00,379.99,6,2,CURDATE()),
('PRD-020','UPS 1200VA','Sistema de respaldo eléctrico','Energía',5,115.00,189.99,10,2,CURDATE());

-- Pedidos de prueba
INSERT INTO pedidos (numero_pedido, cliente_id, fecha_pedido, fecha_envio, estado, total, notas) VALUES
('PED-2024-001', 1, '2024-01-10', '2024-01-13', 'entregado', 1249.93, 'Entrega urgente solicitada'),
('PED-2024-002', 2, '2024-01-15', '2024-01-18', 'entregado', 589.97, NULL),
('PED-2024-003', 3, '2024-02-01', NULL, 'enviado', 899.95, 'Verificar dirección'),
('PED-2024-004', 4, '2024-02-10', NULL, 'procesando', 454.94, NULL),
('PED-2024-005', 5, '2024-02-20', NULL, 'pendiente', 1899.90, 'Pago verificado'),
('PED-2024-006', 6, '2024-03-01', NULL, 'pendiente', 329.97, NULL),
('PED-2024-007', 7, '2024-03-05', NULL, 'procesando', 749.93, 'Cliente frecuente'),
('PED-2024-008', 8, '2024-03-10', NULL, 'pendiente', 264.97, NULL);

-- Detalles de pedidos
INSERT INTO detalle_pedido (pedido_id, producto_id, cantidad, precio_unitario, subtotal) VALUES
(1, 1, 2, 259.99, 519.98),
(1, 2, 3, 89.99, 269.97),
(1, 7, 1, 109.99, 109.99),
(1, 8, 1, 79.99, 79.99),
(2, 4, 2, 129.99, 259.98),
(2, 5, 1, 69.99, 69.99),
(2, 6, 2, 49.99, 99.98),
(3, 9, 1, 289.99, 289.99),
(3, 10, 2, 149.99, 299.98),
(3, 11, 1, 59.99, 59.99),
(4, 3, 5, 39.99, 199.95),
(4, 14, 5, 34.99, 174.95),
(4, 15, 1, 44.99, 44.99),
(5, 13, 2, 349.99, 699.98),
(5, 19, 1, 379.99, 379.99),
(5, 20, 2, 189.99, 379.98),
(6, 16, 1, 229.99, 229.99),
(6, 17, 2, 54.99, 109.98),
(7, 1, 1, 259.99, 259.99),
(7, 4, 1, 129.99, 129.99),
(7, 7, 2, 109.99, 219.98),
(8, 12, 5, 14.99, 74.95),
(8, 18, 5, 22.99, 114.95),
(8, 6, 1, 49.99, 49.99);