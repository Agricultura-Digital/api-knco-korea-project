# API KNCO · Guía de acceso a los datos

Esta guía presenta las estaciones KNCO y sus sensores en el **Proyecto Corea–Chile**, reúne un diccionario de los datos de la API y explica cómo consultarlos mediante **Postman** o la **interfaz HTML**. La API fue desarrollada por **KNCO**, de acuerdo con los requerimientos de **INIA**.

Se puede consultar la **última lectura**, el **historial desde una fecha** o el **historial entre dos fechas**. **La API Key será proporcionada.** La [bitácora histórica](#bitacora) permite conocer los problemas y las intervenciones que pueden afectar los datos consultados.

<a id="indice"></a>

## Índice

1. [Estaciones KNCO](#estaciones)

   - [1.1. Estado de comunicación de la última semana](#comunicacion-semanal)
   - [1.2. Estado actual de las estaciones](#estado-actual)

2. [Diccionario de la API](#diccionario-api)

   - [2.1. identificadores y consulta](#identificadores)
   - [2.2. Cómo se organiza la respuesta](#api-estructura)
   - [2.3. Variables meteorológicas · WSC11](#api-meteorologia)
   - [2.4. Variables de suelo · TEROS 11](#api-suelo)

3. [Acceso a la API mediante Postman](#postman)

   - [3.1. Importar la colección](#postman-importar)
   - [3.2. Ingresar la clave y elegir el dispositivo](#postman-configurar)
   - [3.3. Realizar las consultas](#postman-consultar)
   - [3.4. Revisar la respuesta](#postman-respuesta)
   - [3.5. Si algo no funciona](#postman-ayuda)

4. [Acceso a la API mediante HTML](#html)

   - [4.1. Abrir el archivo e ingresar los datos](#html-abrir)
   - [4.2. Elegir la consulta](#html-consultar)
   - [4.3. Leer y organizar los resultados](#html-resultados)
   - [4.4. Si faltan datos o aparece un error](#html-ayuda)

5. [Bitácora](#bitacora)

   - [5.1. INDEF · KSS25A0003](#kss25a0003)
   - [5.2. Las Nieves · KSS25A0008](#kss25a0008)
   - [5.3. Las Nieves · KSS25A0010](#kss25a0010)
   - [5.4. Los Peumos · KSS25A0002](#kss25a0002)
   - [5.5. Santa Rosa · KSS25A0001](#kss25a0001)
   - [5.6. Laboratorio Quilamapu · KSS25A0007](#kss25a0007)
   - [5.7. Laboratorio Quilamapu · KSS25A0004](#kss25a0004)

*Se puede hacer clic en cualquier imagen para verla en tamaño completo.*

<a id="estaciones"></a>

## 1. Estaciones KNCO

Las estaciones KNCO permiten seguir las condiciones del ambiente y del suelo en los huertos. La red descrita en esta guía reúne cinco equipos en cuatro predios ubicados entre las regiones de Biobío y Maule: uno en INDEF comuna de Los Ángeles, dos en Las Nieves comuna de Pinto, uno en Los Peumos comuna de Linares y uno en Santa Rosa comuna de Chillán. También incluye dos equipos utilizados en el Laboratorio Quilamapu para ensayos de sensores de humedad del suelo, que próximamente serán intalados en terreno.

En terreno, la instalación cuenta con un mástil, un panel solar y un gabinete para los equipos. El panel y la batería permiten mantener su funcionamiento durante el día y la noche. 

Las mediciones llegan al servidor de KNCO y se pueden consultar mediante una API desarrollada por la empresa. En esta guía se describen, desarrollan y prueban dos métodos para acceder a la API: usando la herramienta Postman o una interfaz en HTML y javascript que se ha desarrollado.


<a href="./imagenes/sensor03.png"><img src="./imagenes/sensor03.png" alt="Estación KNCO instalada en un huerto, con mástil, panel solar y gabinete" width="360"></a>

**Figura 1.** Estación instalada en un huerto de avellano. En la fotografía se observan el mástil, el panel solar y el gabinete.

Para observar el ambiente se utiliza el **WSC11**, un equipo compacto de Thies Clima que reúne sensores de temperatura y humedad del aire, presión atmosférica, viento y luminosidad, entre otras funciones. Así, un mismo equipo entrega información sobre distintas condiciones alrededor del cultivo. No todas las estaciones cuentan con este equipo, existen dos estaciones con este sensor. Las etiquetas que aparecen en la API y las observaciones sobre sus valores están en [variables meteorológicas](#api-meteorologia).

<a href="./imagenes/sensor02.png"><img src="./imagenes/sensor02.png" alt="Sensor meteorológico compacto WSC11 de Thies Clima" width="360"></a>

**Figura 2.** WSC11: equipo que reúne las mediciones meteorológicas.

Para observar el suelo se utiliza el **TEROS 11**, de METER Group. Este sensor se instala en contacto con el suelo y mide su contenido de agua y su temperatura. Sus lecturas permiten seguir cómo cambian estas condiciones con el tiempo, por ejemplo, después de un riego. Todas las estaciones cuenta con una unidad de este sensor, siendo el parametro humedad de suelo fundamental para la operación del sistema que se esta desarrollando. En la respuesta de KNCO su modelo aparece escrito como `TERROS-11`; esa etiqueta se conserva tal como la entrega la API en [variables de suelo](#api-suelo).

<a href="./imagenes/sensor01.png"><img src="./imagenes/sensor01.png" alt="Sensor TEROS 11 de METER Group para humedad y temperatura del suelo" width="360"></a>

**Figura 3.** TEROS 11: sensor de humedad y temperatura del suelo.

La ubicación de los equipos en terreno se puede revisar en los mapas de [INDEF](./imagenes/knco_indef.png), [Las Nieves](./imagenes/knco_las_nieves.png), [Los Peumos](./imagenes/knco_los_peumos.png) y [Santa Rosa](./imagenes/knco_santa_rosa.png). Los dos equipos de Laboratorio Quilamapu no tienen mapa en esta guía. Para conocer la situación de cada estación, se debe revisar el [estado actual](#estado-actual).

Las características generales de los sensores se pueden consultar en las fichas del fabricante: [WSC11 · Thies Clima](https://www.thiesclima.com/es/sensores-combinados/estaci%C3%B3n%2Bmeteorol%C3%B3gica%2Bcompact%2Bwsc11~4.9056.xx.00x/) y [TEROS 11 · METER Group](https://metergroup.com/products/teros-11/).

<a id="comunicacion-semanal"></a>

### 1.2. Estado de comunicación de la última semana

![Fecha](https://img.shields.io/badge/Última_revisión-11%2F12%2F2026-007ec6)

El siguiente gráfico muestra la continuidad de las lecturas en la semana del reporte disponible. Se debe reemplazar el gráfico y actualizar sus fechas al incorporar cada nuevo reporte semanal.

**Período mostrado:** 02–11 de diciembre de 2026. **Corte del reporte:** viernes 11 de diciembre a las 12:47 h, horario de Chile (UTC−3).

<a href="./imagenes/estado-estaciones01.png"><img src="./imagenes/estado-estaciones01.png" alt="Continuidad de envíos de cinco estaciones KNCO entre el 16 y el 23 de noviembre de 2026" width="1000"></a>

**Figura 4.** Continuidad de las lecturas de las cinco estaciones KNCO incluidas en el reporte de comunicación.

**Lectura del gráfico:** verde, lecturas continuas; rojo, intervalos de más de 15 minutos entre lecturas; amarillo, sin retorno después de la última lectura; gris, período anterior al primer registro. El reporte no incluye los dos equipos de Laboratorio Quilamapu.

Las causas de las interrupciones y las acciones realizadas se documentan en el diagnóstico y en la [bitácora histórica](#bitacora).

<a id="estado-actual"></a>

### 1.3. Estado actual de las estaciones

![Fecha](https://img.shields.io/badge/Última_revisión-11%2F12%2F2026-007ec6)

El siguiente diagnóstico resume la situación registrada de cada estación KNCO y las acciones realizadas o pendientes a la fecha de revisión indicada.

<a id="actual-kss25a0003"></a>

#### INDEF · KSS25A0003 ![Estado](https://img.shields.io/badge/EN_LÍNEA-22863a)

Batería actual: 5 Ah. La estación pierde comunicación durante la noche y la recupera por la mañana. Está pendiente reemplazar la batería por una de mayor capacidad.

<a id="actual-kss25a0008"></a>

#### Las Nieves · KSS25A0008 ![Estado](https://img.shields.io/badge/EN_LÍNEA-22863a)

Batería actual: 12 Ah. Desde el reemplazo de la batería y la fijación del panel solar a mayor altura, la estación ha transmitido de forma continua, sin lagunas significativas en los datos.

<a id="actual-kss25a0010"></a>

#### Las Nieves · KSS25A0010 ![Estado](https://img.shields.io/badge/EN_LÍNEA-22863a)

Batería actual: 7 Ah. La estación pierde comunicación durante la noche y la recupera por la mañana. Está pendiente reemplazar la batería por una de mayor capacidad y llevar una sierra para retirar las ramas que bloquean el panel solar.

<a id="actual-kss25a0002"></a>

#### Los Peumos · KSS25A0002 ![Estado](https://img.shields.io/badge/EN_LÍNEA-22863a)

Batería actual: 5 Ah. La estación pierde comunicación durante la noche y la recupera por la mañana. Está pendiente reemplazar la batería por una de mayor capacidad.

<a id="actual-kss25a0001"></a>

#### Santa Rosa · KSS25A0001 ![Estado](https://img.shields.io/badge/EN_LÍNEA-22863a)

Batería actual: 12 Ah. Desde el reemplazo de la batería y la fijación del panel solar a mayor altura, la estación ha transmitido de forma continua, sin lagunas significativas en los datos.

<a id="actual-kss25a0007"></a>

#### Laboratorio Quilamapu · KSS25A0007 ![Estado](https://img.shields.io/badge/FUERA_DE_LÍNEA-d73a49)

La estación se utilizó en laboratorio desde septiembre hasta mediados de noviembre para ensayos de sensores de humedad del suelo. Está pendiente su instalación en uno de los huertos.

<a id="actual-kss25a0004"></a>

#### Laboratorio Quilamapu · KSS25A0004 ![Estado](https://img.shields.io/badge/FUERA_DE_LÍNEA-d73a49)

La estación se utilizó en laboratorio desde principios de octubre hasta mediados de noviembre para ensayos de sensores de humedad del suelo. Está pendiente su instalación en uno de los huertos.

<a id="diccionario-api"></a>

## 2. Diccionario de la API

Esta sección se reúne los identificadores de las estaciones y las etiquetas que aparecen en la respuesta JSON de la API. Los nombres de los campos se mantienen exactamente se entregan en la api para que se puedan reconocer en la consulta.

La URL base de la API es **https://knssm.signit.co.kr**. Para acceder a sus datos, se debe realizar la autenticación mediante una **API Key**, que se envía en la cabecera X-API-Key de cada consulta. Esta clave será proporcionada a través de un canal seguro.

**La API utiliza horario UTC tanto en las consultas como en las respuestas. Si las fechas y horas de consulta están en hora local, deben convertirse a UTC antes de enviarlas. Para trabajar con los datos recibidos en hora local, se debe procesar la respuesta de la API y convertir sus fechas y horas a la zona horaria correspondiente.**

<a id="identificadores"></a>

### 2.1. identificadores y consulta

Cada equipo tiene un identificador único. En la consulta se utiliza como device_id y en la respuesta aparece en el campo device json. Todos los equipos cuentan con TEROS 11; únicamente INDEF (KSS25A0003) y Las Nieves (KSS25A0010) cuentan además con WSC11.

**Cuadro 1.** Predios, identificadores de dispositivo y sensores instalados en los siete equipos KNCO.

| Predio | Identificador API (`device_id`) | TEROS 11 | WSC11 |
| --- | --- | :---: | :---: |
| INDEF | `KSS25A0003` | ✓ | ✓ |
| Las Nieves | `KSS25A0008` | ✓ | |
| Las Nieves | `KSS25A0010` | ✓ | ✓ |
| Los Peumos | `KSS25A0002` | ✓ | |
| Santa Rosa | `KSS25A0001` | ✓ | |
| Laboratorio Quilamapu | `KSS25A0007` | ✓ | |
| Laboratorio Quilamapu | `KSS25A0004` | ✓ | |


La URL de cada consulta combina la dirección del servidor, el identificador de la estación (`device_id`) y el tipo de información que se desea obtener. Se pueden realizar **tres consultas**, como se muestra a continuación para Santa Rosa (`KSS25A0001`).

**Última lectura.** Permite obtener la medición más reciente disponible. La URL termina en `/sensors` y no requiere fechas. La lectura puede ser anterior al momento de la consulta, por lo que conviene revisar su fecha y hora.

```text
https://knssm.signit.co.kr/v1/devices/KSS25A0001/sensors
```

**Historial desde una fecha.** Permite obtener las mediciones desde un momento determinado hasta el momento actual, sujeto al límite de registros. Se agrega `/history` y se indica la fecha inicial en `from`. En este ejemplo se solicitan hasta `10000` registros:

```text
https://knssm.signit.co.kr/v1/devices/KSS25A0001/sensors/history?from=2026-11-16T03:00:00Z&limit=10000
```

**Historial entre dos fechas.** Permite consultar un período específico. Funciona como la consulta anterior, pero incorpora `to` para indicar la fecha final:

```text
https://knssm.signit.co.kr/v1/devices/KSS25A0001/sensors/history?from=2026-11-16T03:00:00Z&to=2026-11-17T03:00:00Z&limit=10000
```

Los parámetros comienzan después de `?` y se separan mediante `&`: `from` indica el inicio, `to` el término y `limit` la cantidad máxima de registros. Las fechas se expresan en **UTC**, identificado por la letra `Z` al final.

Para cambiar de estación, se debe reemplazar únicamente el identificador dentro de la URL. Por ejemplo, se cambia `KSS25A0001` por `KSS25A0003` para consultar INDEF. **Todas las consultas requieren la **API Key** en la cabecera `X-API-Key`.**

<a id="api-estructura"></a>

### 2.2. Cómo se organiza la respuesta 

La respuesta JSON identifica el equipo consultado y entrega sus mediciones. En el historial, estas se agrupan en `readings`: cada lectura contiene su fecha y hora en `observed_at` y una lista de sensores en `sensors`. Dentro de cada sensor, `type` indica si los datos son meteorológicos o de suelo y `model` identifica el modelo.

**Cuadro 2.** Campos de la respuesta JSON y descripción de su contenido.

| Campo exacto | Qué contiene |
| --- | --- |
| `device` | Identificador del equipo consultado, por ejemplo, `KSS25A0003`. |
| `device_time_zone` | Zona horaria informada para el equipo; en el ejemplo, `America/Santiago`. |
| `from` | Inicio del período consultado en el historial. |
| `to` | Término del período informado en la respuesta de historial. |
| `count` | Cantidad de lecturas devueltas; en el ejemplo, `16`. |
| `truncated` | Indica si el resultado fue recortado por el límite de registros. Si es `true`, se deben consultar períodos más cortos. |
| `readings` | Lista de lecturas del historial. |
| `observed_at` | Fecha y hora de una lectura. La terminación `Z` indica UTC. |
| `sensors` | Lista de sensores con sus datos para esa lectura. |
| `type` | Tipo de sensor: `weather` para meteorología o `soil` para suelo en el ejemplo. |
| `model` | Modelo informado: `WSC11` o `TERROS-11` en el ejemplo. |

En una consulta de última lectura, se deben revisar `observed_at` y `sensors`; en un historial, se deben revisar esos mismos campos dentro de cada elemento de `readings`. El valor de `device_time_zone` no cambia el significado de una fecha terminada en `Z`: esa fecha sigue expresada en UTC.

Para localizar una variable, se debe identificar primero el sensor por `type` y `model`, sin depender del orden en que aparezca dentro de `sensors`. Por ejemplo, la humedad del aire está en `humidity` dentro del sensor `weather`, mientras que la humedad del suelo está en `soil_humidity` dentro del sensor `soil`.

<a id="api-meteorologia"></a>

### 2.3. Variables meteorológicas · WSC11

Los datos meteorológicos aparecen en un objeto de `sensors` con `type: "weather"` y `model: "WSC11"`. Las siguientes etiquetas están presentes en la respuesta revisada. La descripción permite reconocer cada campo; los valores requieren considerar las observaciones que siguen a la tabla.

**Cuadro 3.** Variables meteorológicas, etiquetas exactas y modelo de sensor informado por la API.

| Variable o dato | Etiqueta exacta en la API | Modelo en la API |
| --- | --- | --- |
| Temperatura del aire | `temperature` | `WSC11` |
| Humedad relativa del aire | `humidity` | `WSC11` |
| Humedad absoluta del aire | `absolute_humidity` | `WSC11` |
| Temperatura del punto de rocío | `dew_point` | `WSC11` |
| Presión atmosférica absoluta | `air_pressure_absolute` | `WSC11` |
| Presión atmosférica relativa | `air_pressure_relative` | `WSC11` |
| Velocidad del viento | `wind_speed` | `WSC11` |
| Dirección del viento | `wind_direction` | `WSC11` |
| Irradiancia solar | `solar_irradiance` | `WSC11` |
| Dato de precipitación; interpretación pendiente en esta API | `precipitation` | `WSC11` |
| Luminosidad hacia el norte | `brightness_north` | `WSC11` |
| Luminosidad hacia el este | `brightness_east` | `WSC11` |
| Luminosidad hacia el sur | `brightness_south` | `WSC11` |
| Luminosidad hacia el oeste | `brightness_west` | `WSC11` |
| Luminosidad crepuscular | `twilight` | `WSC11` |
| Temperatura interna del equipo | `internal_temperature` | `WSC11` |
| Código de estado del sensor | `sensor_status` | `WSC11` |
| Longitud GPS | `gps_longitude` | `WSC11` |
| Latitud GPS | `gps_latitude` | `WSC11` |
| Ángulo de elevación; referencia por confirmar en la API | `elevation_angle` | `WSC11` |
| Dirección geográfica; referencia por confirmar en la API | `geographic_direction` | `WSC11` |

En la configuración actual de la estación **WSC11**, no se registran mediciones para los campos `temperature`, `wind_speed`, `wind_direction`, `solar_irradiance`, `elevation_angle` y `geographic_direction`. Aunque la API los incluya con valor `0`, **estos campos no deben considerarse en el análisis**, ya que esos ceros representan datos no disponibles y no mediciones reales.

Las magnitudes generales del WSC11 se describen en la [ficha técnica de Thies Clima](https://www.thiesclima.com/pdf/en/weather-station/Weather%2BStation%2BCompact%2BWSC11~4.9056.xx.00x/). La respuesta JSON de ejemplo no incluye unidades explícitas ni el detalle de las conversiones aplicadas por la API.

<a id="api-suelo"></a>

### 2.4. Variables de suelo · TEROS 11

Los datos de suelo aparecen en un objeto de `sensors` con `type: "soil"` y `model: "TERROS-11"`. El nombre comercial del sensor es **TEROS 11**, pero al filtrar o programar una consulta se debe respetar la etiqueta `TERROS-11` que devuelve KNCO.

**Cuadro 4.** Datos de suelo, etiquetas exactas y modelo de sensor informado por la API.

| Variable o dato | Etiqueta exacta en la API | Modelo en la API |
| --- | --- | --- |
| Temperatura del suelo | `soil_temperature` | `TERROS-11` |
| Humedad del suelo procesada por la API | `soil_humidity` | `TERROS-11` |
| Valor numérico asociado a la lectura de humedad; ver ejemplo | `vwc` | `TERROS-11` |
| Cadena de datos original del sensor | `raw` | `TERROS-11` |
| Campo de conductividad eléctrica, sin medición disponible en este modelo | `ec` | `TERROS-11` |

La humedad volumétrica del suelo indica cuánto volumen de agua hay respecto al volumen total de suelo y expresada en porcentaje.

El campo `vwc` contiene la lectura numérica del sensor utilizada para calcular la humedad mediante una ecuación de calibración.

La temperatura del suelo se entrega en `soil_temperature`, en grados Celsius. El campo `ec` debe ignorarse para este modelo, porque el **TEROS 11 no mide conductividad eléctrica**, aunque la API lo incluya con valor cero.

El campo `raw` conserva la cadena original enviada por el sensor. Por ejemplo para un raw `"0+2599.86+19.3"`, el `0` identifica su dirección de comunicación, `2599.86` es la lectura utilizada para calcular la humedad y `19.3` corresponde a la temperatura del suelo en °C.


<a id="postman"></a>

## 3. Acceso a la API mediante Postman

Para facilitar las pruebas y comprender el funcionamiento de la API, se ha propuesto utilizar **Postman**. A continuación se presenta una guía con los pasos de configuración y una **colección de consultas desarrollada para la API KNCO**, que simplifica las pruebas y el acceso a los datos de las estaciones.

**Postman** es una aplicación que permite consultar una API y revisar sus respuestas sin necesidad de escribir un programa. En esta guía se utilizará para acceder a los datos de las estaciones KNCO mediante las tres consultas disponibles: última lectura, historial desde una fecha e historial entre dos fechas.

Se puede descargar la aplicación de escritorio desde el [sitio oficial de Postman](https://www.postman.com/downloads/), seleccionando la opción correspondiente al sistema operativo utilizado: Windows, macOS o Linux. En Windows, se debe abrir el archivo `.exe` descargado para instalarla. Luego se podrá importar la colección de consultas proporcionada y configurar la clave de acceso.

Para facilitar el trabajo con Postman, se desarrolló una **colección con las tres consultas a la API KNCO**: última lectura, historial desde una fecha e historial entre dos fechas. La colección incluye las consultas configuradas y las instrucciones para utilizarlas.

Para comenzar, se debe descargar el archivo [KNCO-Postman-documentado.json](./KNCO-Postman-documentado.json) e importarlo en el espacio de trabajo de Postman. Más abajo se explican los pasos para configurar la colección y consultar los datos.

Esta guía toma como referencia **Postman 12**, la versión principal vigente al **11 de diciembre de 2026**, fecha de revisión de esta documentación. Los pasos siguientes explican cómo importar la colección, ingresar la API Key y realizar las consultas.


<a id="postman-importar"></a>

### 3.1. Importar la colección

Se necesitan Postman y el archivo [KNCO-Postman-documentado.json](KNCO-Postman-documentado.json).

1. Se debe abrir Postman e ingresar a **Workspaces**.
2. Se debe abrir el espacio de trabajo. Si se necesita uno nuevo, se debe seleccionar **Create workspace**, escribir `proyecto-corea`, y dejar el resto de las opciones por defecto.
3. Dentro del espacio, se debe abrir **Import**. Según la versión, puede estar dentro de **Use resources or import**. Se debe seleccionar `KNCO-Postman-documentado.json`; también se puede arrastrar el archivo a la ventana de importación.
4. Se debe comprobar que aparezca **KNCO - Postman** en **Collections**, con las tres consultas.

<details>
<summary>Ver capturas: crear el espacio de trabajo</summary>

<table>
  <tr>
    <td align="center" width="50%"><a href="./imagenes/postman01.png"><img src="./imagenes/postman01.png" alt="Acceso al menú Workspaces de Postman" width="330"></a><br><strong>Figura 5.</strong> Paso 1: abrir Workspaces. Se muestra el acceso al menú de espacios de trabajo de Postman.</td>
    <td align="center" width="50%"><a href="./imagenes/postman02.png"><img src="./imagenes/postman02.png" alt="Listado de espacios y botón Create workspace" width="330"></a><br><strong>Figura 6.</strong> Paso 2: Create workspace. Se muestra el listado de espacios y la opción para crear uno nuevo.</td>
  </tr>
  <tr>
    <td align="center"><a href="./imagenes/postman03.png"><img src="./imagenes/postman03.png" alt="Creación del espacio proyecto-corea con Internal y Blank workspace" width="330"></a><br><strong>Figura 7.</strong> Paso 3: configurar el espacio proyecto-corea con las opciones Internal y Blank workspace.</td>
    <td align="center"><a href="./imagenes/postman04.PNG"><img src="./imagenes/postman04.PNG" alt="Espacio proyecto-corea abierto antes de importar la colección" width="330"></a><br><strong>Figura 8.</strong> Paso 4: espacio proyecto-corea creado antes de importar la colección.</td>
  </tr>
</table>

</details>

**Así se ve la colección después de importarla:**

<a href="./imagenes/postman06.PNG"><img src="./imagenes/postman06.PNG" alt="Colección KNCO - Postman importada con sus tres consultas y documentación" width="420"></a>

**Figura 9.** Colección KNCO - Postman importada, con sus tres consultas y documentación.

<a id="postman-configurar"></a>

### 3.2. Ingresar la clave y elegir el dispositivo

Se debe seleccionar el **nombre de la colección** en el panel izquierdo.

**En Authorization:**

1. Se debe mantener **Auth type: API Key**.
2. En **Value**, se debe reemplazar `ingresa-valor-API-Key` por la clave entregada por Esteban Ruiz. Se puede usar el ícono del ojo para verla.
3. Se deben mantener **Key: X-API-Key** y **Add to: Header**. La API Key se envía en la cabecera de la consulta. Al modificar este campo, los cambios se guardan automáticamente.

Esta configuración se aplica automáticamente a las tres consultas.

**En Variables:**

**Cuadro 5.** Variables de la colección de Postman y configuración de la URL base y del dispositivo.

| Variable | Qué hacer |
| --- | --- |
| `base_url` | Mantener `https://knssm.signit.co.kr`. Es la dirección fija del servidor y no debe cambiarse. |
| `device_id` | Ingresar uno de los [identificadores de estación](#identificadores). Por defecto está Santa Rosa: `KSS25A0001`. |

Se deben guardar los cambios. Al cambiar `device_id`, las tres consultas usarán el nuevo equipo. Se puede mantener **No Environment**: esta colección no requiere configurar un entorno.

<table>
  <tr>
    <td align="center" width="50%"><a href="./imagenes/postman07.png"><img src="./imagenes/postman07.png" alt="Configuración de la API Key en Authorization de la colección" width="350"></a><br><strong>Figura 10.</strong> Authorization: ingreso de la clave de acceso de la colección (API Key).</td>
    <td align="center" width="50%"><a href="./imagenes/postman08.PNG"><img src="./imagenes/postman08.PNG" alt="Variables base_url y device_id de la colección" width="350"></a><br><strong>Figura 11.</strong> Variables: selección del equipo mediante device_id y configuración de base_url.</td>
  </tr>
</table>

<a id="postman-consultar"></a>

### 3.3. Realizar las consultas

Se debe abrir una consulta desde el panel izquierdo. En **Docs** se encuentran sus instrucciones; en **Params**, los valores que se pueden cambiar.

**Cuadro 6.** Consultas disponibles en Postman y pasos para ejecutarlas.

| Consulta | Pasos |
| --- | --- |
| **01 - Última lectura** | Se debe abrir la consulta y presionar **Send**. No requiere fechas. |
| **02 - Historial desde una fecha** | En **Params**, se debe cambiar `from`, dejar `limit` en `10000` y presionar **Send**. Se consulta desde ese inicio hasta el momento actual, sujeto al límite. |
| **03 - Historial entre dos fechas** | En **Params**, se deben cambiar `from` y `to`, dejar `limit` en `10000` y presionar **Send**. La fecha final debe ser posterior a la inicial. |

Se deben mantener activadas las casillas de los parámetros que utiliza cada consulta. Los cambios en **Params** afectan solo a esa consulta.

**Ejemplo de fechas:** se debe usar el formato `AAAA-MM-DDTHH:mm:ssZ`. La `Z` indica que el horario de las fechas es UTC.

**Cuadro 7.** Ejemplos de los parámetros de fecha y límite de registros utilizados en las consultas.

| Parámetro | Valor de ejemplo | Significado |
| --- | --- | --- |
| `from` | `2026-11-16T03:00:00Z` | Inicio del período. |
| `to` | `2026-11-17T03:00:00Z` | Término; solo se usa en la consulta 03. |
| `limit` | `10000` | Cantidad máxima de registros solicitados. |

El ejemplo corresponde del 16/11/2026 a las 00:00 al 17/11/2026 a las 00:00 en Chillán, usando UTC−3 para esas fechas. Para otro período, se deben ajustar las fechas y su diferencia con UTC.

<table>
  <tr>
    <td align="center" width="50%"><a href="./imagenes/postman10.png"><img src="./imagenes/postman10.png" alt="Parámetros from y limit del historial desde una fecha" width="350"></a><br><strong>Figura 12.</strong> Params: edición de fechas y límite mediante from y limit en el historial desde una fecha.</td>
    <td align="center" width="50%"><a href="./imagenes/postman11.png"><img src="./imagenes/postman11.png" alt="Documentación incluida en la consulta de última lectura" width="300"></a><br><strong>Figura 13.</strong> Docs: instrucciones de la consulta de última lectura.</td>
  </tr>
</table>

*En algunas capturas la colección aparece como «Documentación Collección». Se deben ubicar las consultas por sus nombres 01, 02 y 03.*

<a id="postman-respuesta"></a>

### 3.4. Revisar la respuesta

Si aparece **200 OK**, la solicitud se completó correctamente. Debajo se muestran los datos en formato JSON.

**Cuadro 8.** Campos de la respuesta en Postman y significado de cada uno.

| Campo | Qué indica |
| --- | --- |
| `device` | Dispositivo consultado. |
| `observed_at` | Fecha y hora de la medición; la `Z` indica UTC. |
| `sensors` | Datos de los sensores, como temperatura y humedad del suelo. |
| `readings` | Lista de mediciones en las consultas de historial. |
| `count` | Cantidad de registros devueltos en el historial. |
| `truncated` | Si es `true`, el resultado se recortó por el límite; se deben consultar períodos más cortos. |

La última lectura puede ser anterior al momento de la consulta. Se debe revisar siempre `observed_at`. Para identificar cada variable y el modelo del sensor, se debe consultar el [diccionario de la API](#diccionario-api).

**Ejemplos de respuestas obtenidas con Santa Rosa:**

<table>
  <tr>
    <td align="center" width="33%"><a href="./imagenes/postman13.PNG"><img src="./imagenes/postman13.PNG" alt="Respuesta 200 OK de última lectura para Santa Rosa" width="245"></a><br><strong>Figura 14.</strong> 01 · Última lectura: respuesta 200 OK de Santa Rosa.</td>
    <td align="center" width="33%"><a href="./imagenes/postman14.PNG"><img src="./imagenes/postman14.PNG" alt="Respuesta 200 OK del historial desde una fecha con 3557 registros" width="245"></a><br><strong>Figura 15.</strong> 02 · Desde una fecha: respuesta 200 OK del historial de Santa Rosa, con 3557 registros.</td>
    <td align="center" width="33%"><a href="./imagenes/postman15.PNG"><img src="./imagenes/postman15.PNG" alt="Respuesta 200 OK del historial entre dos fechas con 145 registros" width="245"></a><br><strong>Figura 16.</strong> 03 · Entre dos fechas: respuesta 200 OK del historial de Santa Rosa, con 145 registros.</td>
  </tr>
</table>

<a id="postman-ayuda"></a>

### 3.5. Si algo no funciona

<details>
<summary><strong>401 Unauthorized: revisar la API Key</strong></summary>

La API solicita una clave válida. Se debe volver a **Authorization de la colección**, revisar la clave proporcionada por Esteban Ruiz, guardar y repetir la consulta. Si se revisa Authorization dentro de una consulta, se debe usar **Inherit auth from parent**.

<a href="./imagenes/postman12.png"><img src="./imagenes/postman12.png" alt="Error 401 Unauthorized: A valid API key is required" width="380"></a>

**Figura 17.** Respuesta 401 Unauthorized por falta de una API Key válida.

</details>

**¿El historial viene vacío?** Se deben revisar el `device_id` y las fechas en UTC; puede no haber mediciones para ese período.

<a id="html"></a>

## 4. Acceso a la API mediante HTML

Para facilitar las pruebas y el acceso a los datos, también se ha desarrollado una **interfaz HTML** que se abre directamente en el navegador. Esta herramienta reúne la configuración, las consultas y la visualización de las respuestas en una sola página. A continuación se presentan los pasos para utilizarla y consultar los datos de las estaciones KNCO.

<a id="html-abrir"></a>

### 4.1. Abrir el archivo e ingresar los datos

1. Con conexión a Internet, se debe abrir [sensor-api-tester_v02.html](./sensor-api-tester_v02.html) con doble clic o desde el navegador. Si esta interfaz se guardó con el nombre `index.html`, se debe abrir ese archivo.
2. Se debe mantener la **URL base** en `https://knssm.signit.co.kr`.
3. Se debe ingresar la **API Key proporcionada**. La opción **Recordar clave en este navegador** permite conservarla para próximas consultas; es opcional.
4. En **Estación / predio**, se debe seleccionar el dispositivo. La lista incluye los siete equipos indicados en esta guía; también permite ingresar otro identificador manualmente.

<a id="html-consultar"></a>

### 4.2. Elegir la consulta

La interfaz tiene dos botones, **Última lectura** e **Historial**. Desde ellos se pueden realizar las tres consultas:

**Cuadro 9.** Opciones de consulta en la interfaz HTML y datos que se deben completar.

| Lo que se necesita | Qué seleccionar y completar |
| --- | --- |
| Última medición disponible | Se debe seleccionar **Última lectura** y presionar **Consultar**. No se necesitan fechas. |
| Historial desde una fecha | Se debe seleccionar **Historial**, completar `from`, dejar `to` vacío y presionar **Consultar**. La consulta llega hasta el momento actual, sujeta al límite de registros. |
| Historial entre dos fechas | Se debe seleccionar **Historial**, completar `from` y `to`, y presionar **Consultar**. El término debe ser posterior al inicio. |

**Las fechas se ingresan en la hora local del computador.** La interfaz las convierte automáticamente a UTC antes de enviarlas a la API. En Postman, en cambio, los ejemplos de esta guía se ingresan directamente en UTC.

El campo **limit** es opcional: se pueden solicitar de `1` a `10000` registros. Si se deja vacío, se aplica el valor predeterminado de la API, indicado en la interfaz como `1000`. Debajo del formulario se muestra la dirección de la consulta que se enviará.

<table>
  <tr>
    <td align="center" width="50%"><a href="./imagenes/html01.PNG"><img src="./imagenes/html01.PNG" alt="Interfaz HTML: URL base, API Key, estación y consulta de última lectura" width="350"></a><br><strong>Figura 18.</strong> Configuración de la URL base, API Key, estación y consulta de última lectura en la interfaz HTML.</td>
    <td align="center" width="50%"><a href="./imagenes/html02.PNG"><img src="./imagenes/html02.PNG" alt="Interfaz HTML: historial con fechas locales y límite de registros" width="350"></a><br><strong>Figura 19.</strong> Configuración del historial en la interfaz HTML con fechas locales y límite de registros.</td>
  </tr>
</table>

<a id="html-resultados"></a>

### 4.3. Leer y organizar los resultados

Una respuesta **HTTP 200 · Consulta exitosa** indica que la solicitud se completó. En **Respuesta** se pueden revisar los datos y ajustar su presentación:

**Cuadro 10.** Opciones de visualización de la respuesta en la interfaz HTML y función de cada control.

| Opción | Para qué sirve |
| --- | --- |
| **Tabla / JSON** | Alternar entre una tabla y la respuesta JSON recibida de la API. |
| **UTC / Hora local / Hora del dispositivo** | Elegir cómo se muestran las fechas en la tabla. La hora local corresponde al computador; la del dispositivo usa la zona informada por la API. |
| **Campos / Etiquetas** | Ver los nombres originales de los campos o sus etiquetas descriptivas. |
| **Tipo de sensor** | Mostrar todos los sensores o filtrar por **Meteorología** o **Suelo**. |
| **Seleccionar columnas** | Elegir las variables que aparecen en la tabla. La fecha de observación permanece visible. |
| **ES / EN / 한국어** | Cambiar el idioma de la interfaz. |
| **?** | Abrir la guía de pruebas y respuestas esperadas de la API. |

Los controles de horario, columnas y sensores se aplican a la vista **Tabla**. La vista **JSON** conserva los valores recibidos. Sus nombres y significados se describen en el [diccionario de la API](#diccionario-api). Se deben usar las barras de desplazamiento para recorrer tablas extensas.

<table>
  <tr>
    <td align="center" width="50%"><a href="./imagenes/html03.PNG"><img src="./imagenes/html03.PNG" alt="Respuesta exitosa de última lectura de Santa Rosa en una tabla HTML" width="350"></a><br><strong>Figura 20.</strong> Última lectura de Santa Rosa presentada en la tabla de la interfaz HTML.</td>
    <td align="center" width="50%"><a href="./imagenes/html04.PNG"><img src="./imagenes/html04.PNG" alt="Respuesta exitosa del historial de INDEF con sus mediciones en una tabla HTML" width="350"></a><br><strong>Figura 21.</strong> Historial de INDEF presentado en la tabla de la interfaz HTML.</td>
  </tr>
</table>

<a id="html-ayuda"></a>

### 4.4. Si faltan datos o aparece un error

- **401:** se debe revisar la API Key ingresada.
- **Sin mediciones:** se deben comprobar la estación y el período solicitado.
- **`truncated: true`:** se debe dividir la consulta en períodos más cortos para recuperar los registros restantes.
- **Lecturas antiguas o valores que requieren revisión:** se deben consultar el [estado actual de la estación](#estado-actual) y la [bitácora histórica](#bitacora), y verificar la fecha de observación.

<a id="bitacora"></a>

## 5. Bitácora

![Fecha](https://img.shields.io/badge/Última_revisión-11%2F12%2F2026-007ec6)

Aquí se conserva el **historial de problemas, mantenciones y soluciones de cada estación**, con los períodos y variables afectados. Se deben consultar estos antecedentes para interpretar los datos descargados de la API.

<a id="kss25a0003"></a>

### 5.1. INDEF · KSS25A0003

**Cuadro 11.** Registro de situaciones, acciones realizadas y resultados en INDEF · KSS25A0003.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 22.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

<a id="kss25a0008"></a>

### 5.2. Las Nieves · KSS25A0008

**Cuadro 12.** Registro de situaciones, acciones realizadas y resultados en Las Nieves · KSS25A0008.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 23.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

<a id="kss25a0010"></a>

### 5.3. Las Nieves · KSS25A0010

**Cuadro 13.** Registro de situaciones, acciones realizadas y resultados en Las Nieves · KSS25A0010.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 24.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

<a id="kss25a0002"></a>

### 5.4. Los Peumos · KSS25A0002

**Cuadro 14.** Registro de situaciones, acciones realizadas y resultados en Los Peumos · KSS25A0002.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 25.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

<a id="kss25a0001"></a>

### 5.5. Santa Rosa · KSS25A0001

**Cuadro 15.** Registro de situaciones, acciones realizadas y resultados en Santa Rosa · KSS25A0001.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 26.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

<a id="kss25a0007"></a>

### 5.6. Laboratorio Quilamapu · KSS25A0007

**Cuadro 16.** Registro de situaciones, acciones realizadas y resultados en Laboratorio Quilamapu · KSS25A0007.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 27.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

<a id="kss25a0004"></a>

### 5.7. Laboratorio Quilamapu · KSS25A0004

**Cuadro 17.** Registro de situaciones, acciones realizadas y resultados en Laboratorio Quilamapu · KSS25A0004.

| Fecha | Situación e impacto en los datos | Acción realizada y resultado | Foto |
| --- | --- | --- | --- |
| 01-12-2026 | Inicio de la adquisición de datos. | Puesta en marcha de la estación. | [<img src="imagenes/img-vitacora/KSS25A0010-v01.jpg" width="50" alt="Foto de bitácora">](imagenes/img-vitacora/KSS25A0010-v01.jpg) |

**Figura 28.** Interior del gabinete, con batería, regulador de carga y conexiones, en la fotografía adjunta a la bitácora.

[Volver al estado actual](#estado-actual) · [Volver al índice](#indice)
