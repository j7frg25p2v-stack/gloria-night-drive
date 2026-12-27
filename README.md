# Gloria Y33

Тюнинг Nissan Gloria Y33 1996 года: меняй цвет, обвес, диски, спойлеры и посадку на фото и в 3D, а потом садись за руль и катайся по лесной дороге или по улицам Новочеркасска.

![Gloria Y33 на зимней дороге](docs/screenshot.jpg)

## Скачать

| Система | Файл |
| --- | --- |
| Windows 10 и 11 | [Gloria-Y33-Windows.exe](https://github.com/j7frg25p2v-stack/my-project/releases/latest/download/Gloria-Y33-Windows.exe) |
| Mac на M1 и новее | [Gloria-Y33-Mac-arm64.dmg](https://github.com/j7frg25p2v-stack/my-project/releases/latest/download/Gloria-Y33-Mac-arm64.dmg) |
| Mac на Intel | [Gloria-Y33-Mac-x64.dmg](https://github.com/j7frg25p2v-stack/my-project/releases/latest/download/Gloria-Y33-Mac-x64.dmg) |
| Ubuntu, Debian, Mint | [Gloria-Y33-Linux.deb](https://github.com/j7frg25p2v-stack/my-project/releases/latest/download/Gloria-Y33-Linux.deb) |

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

Новая версия выходит так: на странице [Releases](https://github.com/j7frg25p2v-stack/my-project/releases) создай релиз с новым тегом, например `v1.0.1`, и отметь «Set as a pre-release». GitHub соберёт установщики с этим номером версии, проверит их запуск, приложит к релизу и сам сделает его последним. После этого его увидят установленные программы.

## Чужие материалы

- Карта: участники [OpenStreetMap](https://www.openstreetmap.org/copyright) и Microsoft Building Footprints через Overture Maps, лицензия ODbL. Рельеф: Terrain Tiles.
- 3D-движок: [three.js](https://threejs.org), MIT.
- Звук выхлопа: engine-sim, Ange Yaghi, MIT.
- Фигура водителя: MakeHuman, CC0.
- Часть звуков: библиотека Mirli (Soundbox), Mirli Sound Licence v1.
