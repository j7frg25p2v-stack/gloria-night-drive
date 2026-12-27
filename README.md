# Gloria Y33

Тюнинг Nissan Gloria Y33 1996 года: меняй цвет, обвес, диски, спойлеры и посадку в 3D, а потом садись за руль и катайся по лесной дороге или по улицам Новочеркасска.

![Белая Gloria Y33 в заносе на лесной дороге](docs/drift.jpg)

## Скриншоты

### Тюнинг

<table>
<tr>
<td width="50%"><img src="docs/tuning-aero.jpg" alt="Обвес, спойлеры и выхлоп"><br>Обвес, спойлеры и выхлоп</td>
<td width="50%"><img src="docs/tuning-night.jpg" alt="Junction Produce на ночной площади"><br>Junction Produce на ночной площади</td>
</tr>
<tr>
<td width="50%"><img src="docs/tuning-wheels.jpg" alt="Диски: модель, диаметр, ширина и вылет"><br>Диски: модель, диаметр, ширина и вылет</td>
<td width="50%"><img src="docs/tuning-color.jpg" alt="Цвет и покрытие кузова"><br>Цвет и покрытие кузова</td>
</tr>
</table>

### Лес

<table>
<tr>
<td width="50%"><img src="docs/forest.jpg" alt="Вечерняя дорога"><br>Вечерняя дорога</td>
<td width="50%"><img src="docs/winter.jpg" alt="Метель"><br>Метель</td>
</tr>
<tr>
<td width="50%"><img src="docs/cabin.jpg" alt="Вид из салона"><br>Вид из салона</td>
<td width="50%"><img src="docs/screenshot.jpg" alt="Меню перед поездкой"><br>Меню перед поездкой</td>
</tr>
</table>

### Новочеркасск

<table>
<tr>
<td width="50%"><img src="docs/city-route.jpg" alt="Московская улица, поездка по маршруту"><br>Московская улица, поездка по маршруту</td>
<td width="50%"><img src="docs/city-day.jpg" alt="Баклановский проспект"><br>Баклановский проспект</td>
</tr>
<tr>
<td width="50%"><img src="docs/city-night.jpg" alt="Московская улица ночью"><br>Московская улица ночью</td>
<td width="50%"><img src="docs/city-evening.jpg" alt="Вечер, камера со стороны"><br>Вечер, камера со стороны</td>
</tr>
</table>

## Скачать

| Система | Файл |
| --- | --- |
| Windows 10 и 11 | [Gloria-Y33-Windows.exe](../../releases/latest/download/Gloria-Y33-Windows.exe) |
| Mac на M1 и новее | [Gloria-Y33-Mac-arm64.dmg](../../releases/latest/download/Gloria-Y33-Mac-arm64.dmg) |
| Mac на Intel | [Gloria-Y33-Mac-x64.dmg](../../releases/latest/download/Gloria-Y33-Mac-x64.dmg) |
| Ubuntu, Debian, Mint | [Gloria-Y33-Linux.deb](../../releases/latest/download/Gloria-Y33-Linux.deb) |

Версия для Mac собирается отдельно и может появиться позже. Если ссылка для Mac не открывается, загляни в [Releases](../../releases) через несколько часов.

Интернет нужен для скачивания и для ссылок на магазины. Сама программа работает и без него.

## Установка

У программы нет платной подписи разработчика, поэтому при первом запуске система может показать предупреждение.

**Windows.** Открой скачанный файл. Если появится синее окно «Система Windows защитила ваш компьютер», нажми «Подробнее», затем «Выполнить в любом случае». Программа установится сама и появится на рабочем столе. Удалить её можно в разделе «Приложения» в настройках Windows.

**Mac.** Открой файл и перетащи Gloria Y33 в «Программы». Попробуй запустить её. Если macOS откажет, открой «Системные настройки», раздел «Конфиденциальность и безопасность», и внизу нажми «Всё равно открыть».

**Linux.** Открой файл в центре приложений или выполни в папке со скачанным файлом:

```bash
sudo apt install ./Gloria-Y33-Linux.deb
```

## Обновления

Программа сама проверяет новые версии на GitHub при запуске и раз в четыре часа. Номер установленной версии виден в заголовке окна.

- **Windows:** обновление скачивается само и ставится, когда ты закрываешь программу.
- **Mac и Linux:** программа сообщит о новой версии и откроет страницу скачивания.

Сохранённый тюнинг при обновлении остаётся.

## Управление

| Клавиши | Действие |
| --- | --- |
| W, S | газ и тормоз |
| A, D | руль |
| Пробел | ручник |
| C | камера |
| F11 | полный экран |

## Запуск из исходников

Нужен Node.js 22 или новее.

```bash
npm install
```

```bash
npm start
```

Новая версия выходит так: на странице [Releases](../../releases) создай релиз с новым тегом, например `v1.0.1`, и отметь «Set as a pre-release». GitHub соберёт установщики с этим номером версии, проверит их запуск, приложит к релизу и сам сделает его последним. После этого его увидят установленные программы.

## Чужие материалы

- Карта: участники [OpenStreetMap](https://www.openstreetmap.org/copyright) и Microsoft Building Footprints через Overture Maps, лицензия ODbL. Рельеф: Terrain Tiles.
- 3D-движок: [three.js](https://threejs.org), MIT.
- Звук выхлопа: engine-sim, Ange Yaghi, MIT.
- Фигура водителя: MakeHuman, CC0.
- Часть звуков: библиотека Mirli (Soundbox), Mirli Sound Licence v1.
