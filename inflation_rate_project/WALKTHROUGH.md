# Inflación global: paso a paso

Transcripción en texto del documento original del proyecto (2024), sin las capturas de pantalla. La carga en PostgreSQL y la sincronización con Snowflake por Airbyte se hicieron a mano, siguiendo estos pasos. El código vigente del ETL está en `inflation_etl.ipynb`, y la configuración vigente de Docker en `postgres_docker.yml` y `.env.example`. Esta guía conserva el código tal como estaba en 2024, salvo la contraseña del ejemplo (`cambiar_esto`) y la ruta del volumen, que ahora es relativa.

## Introducción

En el siguiente proyecto voy a realizar un proceso de ETL a partir de un CSV que contiene datos sobre la inflación de cada país desde el año 1980 hasta el 2024. El objetivo del proyecto es mostrar cómo se integran herramientas como PostgreSQL, Docker, Airbyte y Snowflake.

## Primer paso: proceso de ETL

Creo una carpeta con toda la información del proyecto y, en Visual Studio Code, un notebook de Jupyter llamado `inflation_etl.ipynb`. Al principio del notebook configuro el entorno: actualizo pip e instalo las bibliotecas que uso en el proyecto (están en `requirements.txt`).

Después cargo el conjunto de datos desde el archivo CSV con pandas.

### Subpaso uno: exploración de datos

- Visualizo el conjunto de datos para verificar que la carga fue correcta: 196 filas y 47 columnas.
- Reviso el tipo de dato de cada variable: la mayoría es `float64` y solo dos son `object`. Con `dtypes.value_counts()` confirmo que hay 45 columnas `float64`.
- Con `infl_dt.shape` confirmo 196 filas y 47 columnas.
- Pregunto si existen valores nulos explícitos (`isnull().any()`): todas las columnas `float64` tienen valores nulos.
- Cuento los nulos por columna (`isnull().sum()`): después del año 2000 se hacen menos frecuentes.
- Filtro las filas con algún nulo para ver su naturaleza.

Los nulos tienen distintas causas. Algunas son históricas, como Ucrania, que no registra datos desde 1980 porque se formó como estado independiente después de la disolución de la Unión Soviética, igual que otros países de la URSS. Otras se deben a mejoras en la recopilación de datos o a si los países quisieron compartir esa información. Por eso no aplico ninguna acción sobre estos valores nulos.

### Subpaso dos: transformación

Objetivos:

- Tomar datos desde el 2000 hasta el 2023.
- Armar datasets separados por continentes.
- Agregar una nueva columna que indique el continente al que pertenece cada país.
- Unir esos datasets en uno nuevo.

**Primer objetivo.** Creo un nuevo DataFrame con todos los países y los datos desde el 2000, y uso `melt()` para combinar las columnas de los años en una nueva columna llamada `Year`. Nota: `range(2000, 2023)` toma los años 2000 a 2022.

```python
years = [str(year) for year in range (2000, 2023)]

infl_dt_1 = pd.melt(infl_dt, id_vars=['country_name', 'indicator_name'], value_vars=years, var_name='Year', value_name='Inflation')
```

Luego cambio el nombre de las columnas `country_name` por `Country` e `indicator_name` por `Indicator`:

```python
infl_dt_1 = infl_dt_1.rename(columns={'country_name':'Country', 'indicator_name':'Indicator'})
```

**Segundo objetivo.** Separo los países en datasets según su continente.

África:

```python
country_afr = [ "Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cabo Verde",
    "Cameroon", "Chad", "Comoros", "Democratic Republic of the Congo", "Djibouti", "Egypt",
    "Equatorial Guinea", "Eritrea", "Eswatini", "Ethiopia", "Gabon", "Gambia", "Ghana",
    "Guinea", "Guinea-Bissau", "Ivory Coast", "Kenya", "Lesotho", "Liberia", "Libya",
    "Madagascar", "Malawi", "Mali", "Mauritania", "Mauritius", "Morocco", "Mozambique",
    "Namibia", "Niger", "Nigeria", "Rwanda", "Sao Tome and Principe", "Senegal", "Seychelles",
    "Sierra Leone", "Somalia", "South Africa", "South Sudan", "Sudan", "Tanzania", "Togo",
    "Tunisia", "Uganda", "Zambia", "Zimbabwe", "North Sudan", "Western Sahara"]
infl_dt_1_afr = infl_dt_1[infl_dt_1['Country'].isin(country_afr)]
infl_dt_1_afr
```

América:

```python
country_amer = ["Canada", "United States","Mexico", "Greenland", "Bermuda", "Saint Pierre and Miquelon","Belize", "Costa Rica", "El Salvador", "Guatemala", "Honduras", "Nicaragua", "Panama", "Antigua and Barbuda", "Bahamas", "Barbados", "Cuba", "Dominica", "Dominican Republic", "Grenada", "Haiti", "Jamaica", "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Trinidad and Tobago", "Puerto Rico", "Turks and Caicos Islands", "Cayman Islands", "British Virgin Islands", "United States Virgin Islands", "Anguilla", "Montserrat","Argentina", "Bolivia", "Brazil", "Chile", "Colombia", "Ecuador", "Guyana", "Paraguay", "Peru", "Suriname", "Uruguay", "Venezuela", "French Guiana"]
infl_dt_1_amer = infl_dt_1[infl_dt_1['Country'].isin(country_amer)]
infl_dt_1_amer
```

Asia:

```python
country_asia = ["Afghanistan", "Armenia", "Azerbaijan", "Bahrain", "Bangladesh", "Bhutan","Brunei", "Cambodia", "China", "Cyprus", "Georgia", "India", "Indonesia","Iran", "Iraq", "Israel", "Japan", "Jordan", "Kazakhstan", "Kuwait","Kyrgyzstan", "Laos", "Lebanon", "Malaysia", "Maldives", "Mongolia","Myanmar", "Nepal", "North Korea", "Oman", "Pakistan", "Palestine","Philippines", "Qatar", "Saudi Arabia", "Singapore", "South Korea","Sri Lanka", "Syria", "Taiwan", "Tajikistan", "Thailand", "Turkmenistan","United Arab Emirates", "Uzbekistan", "Vietnam", "Yemen"]
infl_dt_1_as = infl_dt_1[infl_dt_1['Country'].isin(country_asia)]
infl_dt_1_as
```

Europa:

```python
country_eu = ["Albania", "Andorra", "Armenia", "Austria", "Azerbaijan", "Belarus", "Belgium","Bosnia and Herzegovina", "Bulgaria", "Croatia", "Cyprus", "Czech Republic","Denmark", "Estonia", "Finland", "France", "Georgia", "Germany", "Greece","Hungary", "Iceland", "Ireland", "Italy", "Kazakhstan", "Kosovo", "Latvia", "Liechtenstein", "Lithuania", "Luxembourg", "Malta", "Moldova", "Monaco","Montenegro", "Netherlands", "North Macedonia", "Norway", "Poland", "Portugal", "Romania", "Russia", "San Marino", "Serbia", "Slovakia","Slovenia", "Spain", "Sweden", "Switzerland", "Turkey", "Ukraine", "United Kingdom", "Vatican City", "Faroe Islands", "Gibraltar"]
infl_dt_1_eu = infl_dt_1[infl_dt_1['Country'].isin(country_eu)]
infl_dt_1_eu
```

Oceanía:

```python
country_ocean = ["Australia", "Fiji", "Marshall Islands", "Solomon Islands", "Kiribati", "Micronesia", "Nauru", "New Zealand", "Palau", "Papua New Guinea","Samoa", "Tonga", "Tuvalu", "Vanuatu"]
infl_dt_1_oc = infl_dt_1[infl_dt_1['Country'].isin(country_ocean)]
infl_dt_1_oc
```

**Tercer objetivo.** Creo la nueva columna y guardo cada continente en un CSV dentro de la carpeta `csv/`:

```python
# AFRICA
infl_dt_1_afr['Continent'] = 'AFR'
df_infl_dt_afr = pd.DataFrame(infl_dt_1_afr)
df_infl_dt_afr.to_csv('./csv/infl_dt_afr.csv')
# AMERICA
infl_dt_1_amer['Continent'] = 'AMER'
df_infl_dt_amer = pd.DataFrame(infl_dt_1_amer)
df_infl_dt_amer.to_csv('./csv/infl_dt_amer.csv')
# ASIA
infl_dt_1_as['Continent'] = 'AS'
df_infl_dt_as = pd.DataFrame(infl_dt_1_as)
df_infl_dt_as.to_csv('./csv/infl_dt_as.csv')
# EUROPA
infl_dt_1_eu['Continent'] = 'EU'
df_infl_dt_eu = pd.DataFrame(infl_dt_1_eu)
df_infl_dt_eu.to_csv('./csv/infl_dt_eu.csv')
# OCEANIA
infl_dt_1_oc['Continent'] = 'OC'
df_infl_dt_oc = pd.DataFrame(infl_dt_1_oc)
df_infl_dt_oc.to_csv('./csv/infl_dt_oc.csv')
```

**Cuarto objetivo.** Uno los datasets en uno nuevo: creo una lista llamada `data_frames` con todos los DataFrames y los combino.

```python
data_frames = [df_infl_dt_afr, df_infl_dt_amer, df_infl_dt_as, df_infl_dt_eu, df_infl_dt_oc]
inflation_data = pd.concat(data_frames, ignore_index= True)
inflation_data
```

### Subpaso tres: carga

Guardo el DataFrame combinado en un nuevo CSV dentro de la carpeta `csv/`:

```python
df = pd.DataFrame(inflation_data)
df.to_csv('./csv/inflation_data.csv')
```

## Segundo paso: desplegar PostgreSQL con Docker

Creo el archivo `postgres_docker.yml` con la configuración para desplegar un contenedor de PostgreSQL con Docker Compose: la imagen, el nombre del contenedor, las variables de entorno (como la contraseña de la base), los puertos que se exponen y los volúmenes que se montan. El archivo de 2024 era este:

```yaml
version: '3.1'
services:
  postgres:
    image: postgres:latest
    container_name: inflation_postgres
    restart: always
    environment:
      POSTGRES_PASSWORD: cambiar_esto
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./csv:/inflation_csv

volumes:
  pgdata:
```

En la terminal del editor ejecuto:

```bash
docker compose -f postgres_docker.yml up -d
```

Esto inicia en segundo plano los servicios definidos en el archivo, es decir, el contenedor de PostgreSQL.

Desde la terminal del contenedor me conecto a PostgreSQL:

```bash
psql -U postgres
```

Creo una base de datos:

```sql
CREATE DATABASE INFLATION_GLOBAL;
```

Con la base creada, falta crear las tablas: una con la inflación a nivel global y otras a nivel continental. Primero ingreso a la base:

```sql
\c inflation_global;
```

Creo la tabla para la inflación global:

```sql
CREATE TABLE infl_global (
    Id SERIAL PRIMARY KEY,
    Country VARCHAR(255),
    Indicator VARCHAR(50),
    Year INT,
    Inflation FLOAT,
    Continent VARCHAR(255)
);
```

Cargo en la tabla el contenido de `inflation_data.csv`:

```sql
\COPY infl_global FROM './inflation_csv/inflation_data.csv' DELIMITER ',' CSV HEADER;
```

### Datos continentales

Me desconecto de esa base para crear otra llamada `inflation_continent` y conectarme a ella:

```sql
CREATE DATABASE INFLATION_CONTINENT;
\c inflation_continent;
```

Creo una tabla por continente:

```sql
CREATE TABLE inflation_africa (
    Id SERIAL PRIMARY KEY,
    Country VARCHAR(255),
    Indicator VARCHAR(50),
    Year INT,
    Inflation FLOAT,
    Continent VARCHAR(255)
);
CREATE TABLE inflation_america (
    Id SERIAL PRIMARY KEY,
    Country VARCHAR(255),
    Indicator VARCHAR(50),
    Year INT,
    Inflation FLOAT,
    Continent VARCHAR(255)
);
CREATE TABLE inflation_asia (
    Id SERIAL PRIMARY KEY,
    Country VARCHAR(255),
    Indicator VARCHAR(50),
    Year INT,
    Inflation FLOAT,
    Continent VARCHAR(255)
);
CREATE TABLE inflation_europa (
    Id SERIAL PRIMARY KEY,
    Country VARCHAR(255),
    Indicator VARCHAR(50),
    Year INT,
    Inflation FLOAT,
    Continent VARCHAR(255)
);
CREATE TABLE inflation_oceania (
    Id SERIAL PRIMARY KEY,
    Country VARCHAR(255),
    Indicator VARCHAR(50),
    Year INT,
    Inflation FLOAT,
    Continent VARCHAR(255)
);
```

Y cargo la información de cada una:

```sql
\COPY inflation_africa FROM './inflation_csv/infl_dt_afr.csv' DELIMITER ',' CSV HEADER;
\COPY inflation_america FROM './inflation_csv/infl_dt_amer.csv' DELIMITER ',' CSV HEADER;
\COPY inflation_asia FROM './inflation_csv/infl_dt_as.csv' DELIMITER ',' CSV HEADER;
\COPY inflation_europa FROM './inflation_csv/infl_dt_eu.csv' DELIMITER ',' CSV HEADER;
\COPY inflation_oceania FROM './inflation_csv/infl_dt_oc.csv' DELIMITER ',' CSV HEADER;
```

Así termina el segundo paso: las dos bases quedan cargadas en PostgreSQL con sus tablas y su información.

## Tercer paso: preparar Snowflake para la conexión con Airbyte

Uso Snowflake como destino de los datos que más adelante transfiere Airbyte. Snowflake ofrece una cuenta de prueba gratuita por 30 días. Al registrarse, Snowflake envía un correo con varios datos; el más importante es la "Dedicated Login URL", que se usa después como host en Airbyte.

Airbyte publica en su página (https://airbyte.com/how-to-sync/postgresql-to-snowflake-data-cloud) un script para preparar el entorno de Snowflake. En una hoja de trabajo nueva de Snowflake (Worksheets, botón "+") copio este script:

```sql
-- set variables (these need to be uppercase)
set airbyte_role = 'AIRBYTE_ROLE';
set airbyte_username = 'AIRBYTE_USER';
set airbyte_warehouse = 'AIRBYTE_WAREHOUSE';
set airbyte_database = 'AIRBYTE_DATABASE';
set airbyte_schema = 'AIRBYTE_SCHEMA';

-- set user password
set airbyte_password ='YOUR_AIRBYTE_PASSWORD';

begin;

-- create Airbyte role
use role securityadmin;
create role if not exists identifier($airbyte_role);
grant role identifier($airbyte_role) to role SYSADMIN;

-- create Airbyte user
create user if not exists identifier($airbyte_username)
password = $airbyte_password
default_role = $airbyte_role
default_warehouse = $airbyte_warehouse;

grant role identifier($airbyte_role) to user identifier($airbyte_username);

-- change role to sysadmin for warehouse/database steps
use role sysadmin;

-- create Airbyte warehouse
create warehouse if not exists identifier($airbyte_warehouse)
warehouse_size = xsmall
warehouse_type = standard
auto_suspend = 60
auto_resume = true
initially_suspended = true;

-- create Airbyte database
create database if not exists identifier($airbyte_database);

-- grant Airbyte warehouse access
grant USAGE
on warehouse identifier($airbyte_warehouse)
to role identifier($airbyte_role);

-- grant Airbyte database access
grant OWNERSHIP
on database identifier($airbyte_database)
to role identifier($airbyte_role);

commit;

begin;

USE DATABASE identifier($airbyte_database);

-- create schema for Airbyte data
CREATE SCHEMA IF NOT EXISTS identifier($airbyte_schema);

commit;

begin;

-- grant Airbyte schema access
grant OWNERSHIP
on schema identifier($airbyte_schema)
to role identifier($airbyte_role);

commit;
```

Modifico las primeras líneas con mi rol, usuario, warehouse, base de datos (`INFLATION`) y los schemas (`INFLATION_GLOBAL` e `INFLATION_CONTINENT`) que uso después en la sincronización, con una contraseña propia, y ejecuto el script.

## Cuarto paso: conexión con Airbyte

Descargo el repositorio de Airbyte (https://github.com/airbytehq/airbyte). Desde la carpeta del proyecto:

```bash
git clone --depth=1 https://github.com/airbytehq/airbyte.git
cd airbyte
bash run-ab-platform.sh
```

El script descarga las imágenes y crea los contenedores que necesita la plataforma Airbyte. Con los contenedores corriendo, abro http://localhost:8000 y hago clic en "New connection".

En esa sección se configura la conexión entre la fuente y el destino de los datos: primero se elige la fuente y se cargan sus datos de autenticación y configuración; después, el destino; por último, la sincronización.

1. **Fuente:** "Set up a new source", Postgres. Nombre `Postgres_infl_global`, host `localhost`, puerto `5432`, base `inflation_global`, usuario `postgres` y la contraseña de PostgreSQL. Método de actualización: "Detect Changes with Xmin System Column". Luego "Set up source".
2. **Destino:** "Set up a new destination", Snowflake. En "Host" va la Dedicated Login URL del correo de Snowflake. Role, Warehouse, Database, Default Schema (`INFLATION_GLOBAL`) y Username son los valores definidos en el script del tercer paso. En "Authorization Method" elijo "Username and Password" y uso la contraseña definida en `set airbyte_password`.
3. **Conexión:** "Schedule type" en "Manual". En "Activate the streams you want to sync" aparece la tabla creada en PostgreSQL (`infl_global`), con modo "Incremental | Append + Deduped" y clave primaria `id`. Luego "Set up connection" y "Sync now".

Cuando termina la sincronización, en Snowflake, en la base `INFLATION`, el schema `INFLATION_GLOBAL` tiene la tabla `INFL_GLOBAL` con toda la información.

Para los datos continentales repito el proceso con una nueva conexión: la fuente es `Postgres_infl_cont` (base `inflation_continent`) y el destino es Snowflake con Default Schema `INFLATION_CONTINENT`. Activo las cinco tablas (`inflation_africa`, `inflation_america`, `inflation_asia`, `inflation_europa`, `inflation_oceania`) y sincronizo.

Por último, en Snowflake verifico que las tablas y su información se hayan sincronizado: el schema `INFLATION_CONTINENT` muestra las cinco tablas.
