# ERP Django

Sistema ERP en desarrollo construido con Django. Actualmente incluye autenticación de usuarios y un dashboard con control de acceso por roles y módulos.

> ⚠️ **Proyecto en desarrollo**: la funcionalidad está incompleta y puede cambiar sin previo aviso.

## Tecnologías

- Python 3.14
- Django 6.1
- SQLite (base de datos de desarrollo)
- Tailwind CSS (vía CDN en las plantillas)

## Estructura del proyecto

```
erp-django/
├── erp_django/       # Configuración del proyecto (settings, urls, wsgi/asgi)
├── users/            # Usuarios, roles y login/logout
├── core/             # Dashboard y vistas principales
├── manage.py
└── db.sqlite3
```

## Módulos previstos

El dashboard contempla los siguientes módulos, cuyo acceso se define por rol:

- Clientes
- Proveedores
- Materiales
- Compras
- Ventas
- Inventario
- Contabilidad
- Reportes

Cada módulo tiene tres niveles de permiso: `0` sin acceso, `1` solo lectura y `2` creación y modificación.

## Puesta en marcha

1. Clona el repositorio y entra en la carpeta del proyecto.

2. Crea y activa un entorno virtual:

   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   # source venv/bin/activate # Linux / macOS
   ```

3. Instala Django:

   ```bash
   pip install django
   ```

   > Si prefieres usar el entorno virtual ya incluido en el repositorio, basta con activarlo.

4. Aplica las migraciones:

   ```bash
   python manage.py migrate
   ```

5. Crea un superusuario para acceder al admin:

   ```bash
   python manage.py createsuperuser
   ```

6. Inicia el servidor de desarrollo:

   ```bash
   python manage.py runserver
   ```

La aplicación estará disponible en `http://127.0.0.1:8000/`.

## Rutas principales

| Ruta          | Descripción                          |
| ------------- | ------------------------------------ |
| `/login/`     | Inicio de sesión                     |
| `/logout/`    | Cierre de sesión                     |
| `/dashboard/` | Panel principal (requiere login)     |
| `/admin/`     | Administración de Django             |

## Estado actual

- [x] Modelo de usuario personalizado
- [x] Roles y permisos por módulo
- [x] Login y logout
- [x] Dashboard con módulos según permisos
- [ ] Módulos funcionales (clientes, compras, ventas, etc.)
- [ ] Registro de usuarios
- [ ] Validaciones de permisos en las vistas de cada módulo
