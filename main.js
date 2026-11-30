'use strict';

/**
 * 2.5 Zone Climate
 *
 * Bootstrap UI only. This build observes climate-related SOME/IP status
 * interfaces and displays the raw reported state. It does not write signals,
 * call Tasu methods, open diagnostic sessions or actuate IHKA.
 *
 * The MGU App Kit runtime is supplied by the pinned upstream build workflow:
 * kit/runtime/* is packaged as ./kit/* by its build.py.
 */
const mgu = require('./kit/mgu');
const G = require('./kit/gauges');
const { withAlpha } = require('./kit/canvas');
const { ClimateState } = require('./climate_state');
const { ReadOnlyDiag } = require('./kit/readonly-diag');
const { Diag } = require('./kit/diag');
const { IhkaActuator, isEligibleIhka, temperatureToPosition } = require('./ihka_actuator');
const { ECU } = require('./kit/ecus');
const { identifyVehicle, createInitialProfile } = require('./vehicle_profile');
const { grabCatalog, DEFAULT_SOURCE } = require('./catalog_grabber');
const { temperatureTickPolygons } = require('./climate_scale_geometry');

const W = 1600, H = 520;
const PAGES = ['Climate', 'IHKA status', 'System', 'Catalog', 'SOME/IP explorer', 'IHKA test'];
const SIGNALS = {
    master: 'de.bmw.infotainment.climate.climatemaster.ClimateMaster',
    climate: 'de.bmw.infotainment.climate.Climate',
    climate2: 'de.bmw.infotainment.climate.Climate2'
};
const SIGNAL_LABELS = {
    master: 'ClimateMaster',
    climate: 'Climate',
    climate2: 'Climate2'
};

mgu.run({
    async start(ctx) {
        const { ui, log, signals } = ctx;
        const state = new ClimateState();
        let page = 0;
        const signalStates = { master: 'waiting', climate: 'waiting', climate2: 'waiting' };
        const signalErrors = Object.create(null);
        let catalogResult = null;
        let catalogBusy = false;
        let catalogAnalysis = null;
        let vehicleProfile = createInitialProfile();
        let vehicleScanStarted = false;
        const ihkaActuator = new IhkaActuator(signals, log, Diag);
        let ihkaTransportStatus = 'initializing';
        let ihkaArmed = false;
        let ihkaBusy = false;
        let ihkaLastResult = 'No command sent';
        let ihkaOrdinaryAccepted = false;
        let ihkaTemperatureC = 22;
        let ihkaLocked = false;
        let ihkaLockReason = '';
        let ihkaTouching = false;
        let ihkaDebounce = null;

        const watch = (key, iface, handlers) => {
            if (!signals || typeof signals.watch !== 'function') {
                signalStates[key] = 'error';
                signalErrors[key] = 'SOME/IP signal API unavailable';
                return;
            }

            const wrapped = Object.create(null);
            Object.keys(handlers).forEach((field) => {
                wrapped[field] = (value) => {
                    signalStates[key] = 'live';
                    handlers[field](value);
                };
            });

            // The kit's watch() resolves with { error, available, ... } on
            // setup failures; it does not necessarily reject its promise.
            Promise.resolve(signals.watch(iface, '1', wrapped, log)).then((sub) => {
                if (sub && sub.error) {
                    signalStates[key] = 'error';
                    signalErrors[key] = sub.error;
                    log.warn('climate signals ' + iface + ': ' + sub.error);
                } else if (signalStates[key] !== 'live') {
                    signalStates[key] = sub && sub.available ? 'available' : 'waiting';
                }
            }).catch((error) => {
                signalStates[key] = 'error';
                signalErrors[key] = String(error && error.message || error);
                log.warn('climate signals ' + iface + ': ' + signalErrors[key]);
            });
        };

        watch('master', SIGNALS.master, {
            statusClimateSystemOn: (v) => state.update('climateSystem', v),
            statusAirCondAC: (v) => state.update('airConditioning', v),
            statusAirCondMaxAC: (v) => state.update('maxAirConditioning', v),
            statusTemperature: (v) => state.update('zoneTemperatureSetpoints', v)
        });
        watch('climate', SIGNALS.climate, {
            statusSeatHeatingDR: (v) => state.update('seatHeatingDriver', v),
            statusSeatHeatingDRR: (v) => state.update('seatHeatingDriverRear', v),
            statusSeatHeatingPS: (v) => state.update('seatHeatingPassenger', v),
            statusSeatHeatingPSR: (v) => state.update('seatHeatingPassengerRear', v)
        });
        watch('climate2', SIGNALS.climate2, {
            statusTemperatureInside: (v) => state.update('cabinTemperature', v),
            statusACFrontFunctions: (v) => state.update('acFrontFunctions', v),
            statusACFront: (v) => state.update('acFront', v),
            statusAirConditionDRStatus: (v) => state.update('blower', v),
            statusActualValuePowerACCompressor: (v) => state.update('compressorPower', v)
        });

        // MGU22 visual tokens: deep blue-black surfaces, cool neutral text and restrained ice-blue accent.
        // This is a consistent app-level skin, not a claim to reproduce BMW's proprietary HMI assets.
        const mgu22Theme = Object.assign({}, ctx.theme(), {
            bg: '#090909', panelTop: '#242424', panelBottom: '#171717',
            panelEdge: '#414141', track: '#303030', tick: '#777777',
            text: '#f2f2f2', dim: '#a3a3a3', accent: '#fb5326', off: '#626262',
            accent2: '#ff8766', ok: '#69c6a5', warn: '#e7b66e',
            crit: '#ef6c70', hot: '#e45a61', cold: '#4da9e8', sel: '#fb5326',
            stripes: ['#fb5326']
        });

        function drawPanel(cv, t, title) {
            const x = 24, y = 44, w = 1552, h = 468;
            cv.gradientRect(x, y, w, h, [
                [0, withAlpha('#d0d0d0', 0.075)],
                [1, withAlpha('#888888', 0.025)]
            ]);
            cv.fillRect(x, y, w, 1, withAlpha('#d0d0d0', 0.2));
            cv.fillRect(x, y + h - 1, w, 1, withAlpha('#d0d0d0', 0.12));
            cv.fillRect(x, y, 1, h, withAlpha('#d0d0d0', 0.12));
            cv.fillRect(x + w - 1, y, 1, h, withAlpha('#d0d0d0', 0.12));
            cv.quad([[x, y], [x + 176, y], [x + 166, y + 4], [x, y + 4]], t.accent2);
            cv.quad([[x + w - 210, y + h], [x + w, y + h - 72], [x + w, y + h], [x + w - 150, y + h]], withAlpha('#b0b0b0', 0.035));
            if (title) cv.text(String(title), x + 18, y + 42, 26, t.text, { font: 'bold' });
        }

        // Shared MGU22 component primitives. Keep geometry and state semantics
        // consistent across the vehicle-facing screen and diagnostic pages.
        function drawSectionLabel(cv, t, x, y, label) {
            cv.text(String(label).toUpperCase(), x, y, 15, t.dim,
                { font: 'bold', spacing: 1.1 });
        }

        function drawStatusPill(cv, t, x, y, width, label, status) {
            const colour = status === 'live' || status === 'available' ? t.ok :
                status === 'error' ? t.crit :
                status === 'warning' ? t.warn : t.dim;
            cv.roundRect(x, y, width, 30, 5, withAlpha(colour, 0.13));
            cv.fillRect(x, y, 2, 30, colour);
            cv.text(String(label).toUpperCase(), x + 12, y + 20, 15, colour,
                { font: 'bold', spacing: 0.8 });
        }

        function drawDataRow(cv, t, x, y, width, label, value, valueColour, active, inactive) {
            cv.text(String(label), x, y, 16, t.dim);
            cv.text(String(value), x + Math.round(width * 0.44), y, 17,
                active ? t.accent : inactive ? t.off : (valueColour || t.text));
            cv.fillRect(x, y + 8, width, 1, withAlpha(t.tick, 0.2));
        }

        function isEnabledStatus(value) {
            const normalized = String(value).trim().replace(/^["']|["']$/g, '').toUpperCase();
            return normalized === 'ON' || normalized === 'ACTIVE' ||
                normalized === 'TRUE' || normalized === '1';
        }

        function isDisabledStatus(value) {
            const normalized = String(value).trim().replace(/^[\"']|[\"']$/g, '').toUpperCase();
            return normalized === 'OFF' || normalized === 'INACTIVE' ||
                normalized === 'FALSE' || normalized === '0';
        }

        function drawMetric(cv, t, x, y, label, value, unit) {
            drawSectionLabel(cv, t, x, y, label);
            cv.text(String(value), x, y + 58, 38, t.text);
            if (unit) cv.text(String(unit), x + 2, y + 82, 15, t.dim);
        }

        function drawNotice(cv, t, x, y, label, status) {
            const colour = status === 'error' ? t.crit :
                status === 'warning' ? t.warn : t.dim;
            cv.fillRect(x, y - 16, 3, 24, colour);
            cv.text(String(label), x + 14, y, 16, colour);
        }

        function drawRear(cv, t) {
            drawPanel(cv, t, 'Climate');

            // Primary content: one clearly dominant rear-zone area.
            drawSectionLabel(cv, t, 64, 130, 'Rear zone');
            cv.text('Temperature scale · preview only', 64, 174, 23, t.text);

            // Keep the existing segmented scale geometry untouched in this pass.
            const left = 112, right = 1010, y = 264;
            const TEMP_MIN = 16, TEMP_MAX = 28, TEMP_STEP = 0.5;
            const positions = Math.round((TEMP_MAX - TEMP_MIN) / TEMP_STEP) + 1;
            const totalWidth = right - left;
            const marks = temperatureTickPolygons({
                left, right, top: y, count: positions, gap: 1, height: 3, skew: 3
            });
            marks.forEach((points) => cv.quad(points, '#92999f'));
            cv.fillRect(left, y + 3, totalWidth, 1, '#151b21');

            const markerX = (left + right) / 2;
            const markerTop = y - 8;
            const markerWidth = 32;
            const markerHeight = 12;
            for (let row = 0; row < markerHeight; row++) {
                const inset = Math.min(row, Math.floor((markerWidth - 1) / 2));
                cv.fillRect(markerX - markerWidth / 2 + inset, markerTop + row,
                    markerWidth - inset * 2, 1, '#f1f2f3');
            }
            cv.fillRect(markerX - 1, markerTop + 2, 2, 7, '#697078');
            cv.fillRect(left - 24, y - 1, 22, 6, '#0876c7');
            cv.fillRect(right + 2, y - 1, 22, 6, '#e01e38');

            // Secondary information column: provider availability and raw,
            // un-decoded setpoint payload. No assumed units or write controls.
            cv.fillRect(1080, 124, 1, 286, withAlpha(t.tick, 0.28));
            drawSectionLabel(cv, t, 1120, 132, 'Zone data');
            const masterStatus = signalStates.master || 'waiting';
            const masterLabel = masterStatus === 'live' ? 'LIVE' :
                masterStatus === 'available' ? 'AVAILABLE' :
                masterStatus === 'error' ? 'ERROR' : 'WAITING';
            drawStatusPill(cv, t, 1120, 150, 360, 'ClimateMaster · ' + masterLabel, masterStatus);

            drawSectionLabel(cv, t, 1120, 222, 'Reported temperature setpoints');
            const setpointEntry = state.entries().find((entry) => entry.key === 'zoneTemperatureSetpoints');
            const setpointValue = setpointEntry ? setpointEntry.value : 'Waiting for data';
            cv.text(setpointValue.length > 39 ? setpointValue.slice(0, 36) + '…' : setpointValue,
                1120, 258, 18, setpointEntry ? t.text : t.dim);
            cv.text('Raw payload · decoding not validated', 1120, 286, 14, t.dim);

            drawSectionLabel(cv, t, 1120, 342, 'Interface mode');
            drawStatusPill(cv, t, 1120, 360, 170, 'Read only', 'waiting');
            drawNotice(cv, t, 64, 465,
                'Read-only preview · no temperature changes or actuator commands are sent',
                'warning');
        }

        function drawStatus(cv, t) {
            drawPanel(cv, t, 'IHKA / climate signal monitor');

            Object.keys(SIGNALS).forEach((key, index) => {
                const x = 64 + index * 496;
                const status = signalStates[key];
                const colour = status === 'live' || status === 'available' ? t.accent :
                    status === 'error' ? t.crit : t.dim;
                const label = status === 'live' ? 'LIVE' :
                    status === 'available' ? 'PROVIDER AVAILABLE' :
                    status === 'error' ? 'ERROR' : 'WAITING';
                cv.text(SIGNAL_LABELS[key], x, 112, 18, t.dim, { font: 'bold' });
                drawStatusPill(cv, t, x, 126, 440, label, status);
            });

            const rows = state.entries();
            if (!rows.length) {
                cv.text('Waiting for climate status values…', 64, 220, 26, t.dim);
            } else {
                rows.slice(0, 13).forEach((row, index) => {
                    const y = 190 + index * 22;
                    const value = row.value.length > 105 ? row.value.slice(0, 102) + '…' : row.value;
                    drawDataRow(cv, t, 64, y, 1460, row.label, value, null, isEnabledStatus(row.value), isDisabledStatus(row.value));
                });
            }

            const errors = Object.keys(signalErrors).map((key) =>
                SIGNAL_LABELS[key] + ': ' + signalErrors[key]);
            if (errors.length) {
                drawNotice(cv, t, 64, 486, 'Signal setup warning: ' + errors.join(' | '), 'warning');
            } else {
                drawNotice(cv, t, 64, 486, 'Read-only monitor · raw values · no diagnostic requests or actuator commands', 'neutral');
            }
        }


        function drawIhkaActuator(cv, t) {
            drawPanel(cv, t, 'IHKA rear flap · experimental RoutineControl');
            const unit = (vehicleProfile.units || []).find((item) => Number(item.address) === 0x78);
            drawSectionLabel(cv, t, 64, 120, 'Target ECU');
            drawStatusPill(cv, t, 64, 138, 300,
                unit ? 'IHKA · 0x78 DISCOVERED' : 'IHKA · NOT DISCOVERED',
                unit ? 'available' : 'error');
            cv.text('SGBD index: ' + (unit && unit.sgbd ? unit.sgbd : 'not available'),
                64, 190, 18, t.text);
            cv.text('TASU transport: ' + ihkaTransportStatus, 64, 226, 17, t.dim);
            drawSectionLabel(cv, t, 64, 270, 'Rear temperature · 0.5 °C increments');
            const trackLeft = 120, trackRight = 1020, trackY = 316;
            const trackWidth = trackRight - trackLeft;
            // 13 visible ticks mark whole degrees; 25 selectable positions retain 0.5 °C steps.
            // Half-degree selections sit exactly midway between adjacent whole-degree ticks.
            const selectedIndex = Math.round((ihkaTemperatureC - 16) / 0.5);
            const fraction = selectedIndex / 24;
            cv.fillRect(trackLeft, trackY, trackWidth, 6, '#303840');
            cv.fillRect(trackLeft, trackY, Math.round(trackWidth * fraction), 6, t.accent);
            // Restore the original 25 half-degree ticks and alternating
            // major/minor tick silhouette from before the count was reduced.
            for (let i = 0; i <= 24; i++) {
                const tickCenterX = trackLeft + trackWidth * i / 24;
                const major = i % 2 === 0;
                cv.fillRect(Math.round(tickCenterX), trackY - (major ? 10 : 5), 2,
                    major ? 22 : 12, '#aeb5bb');
            }
            const markerX = trackLeft + trackWidth * fraction;
            cv.fillRect(Math.round(markerX) - 5, trackY - 15, 10, 36, t.text);
            cv.text('16 °C', trackLeft - 8, 354, 17, t.dim);
            cv.text('28 °C', trackRight - 50, 354, 17, t.dim);
            cv.text(ihkaTemperatureC.toFixed(1) + ' °C', 1100, 310, 38, t.text, { font: 'bold' });
            const mapped = temperatureToPosition(ihkaTemperatureC);
            cv.text('Flap: ' + mapped.percent + '%  ·  XX: ' +
                mapped.byte.toString(16).padStart(2, '0').toUpperCase(), 1100, 344, 18, t.dim);
            cv.text('31 01 A1 22 17 ' + mapped.byte.toString(16).padStart(2, '0').toUpperCase(),
                64, 408, 24, t.text, { font: 'bold' });
            drawStatusPill(cv, t, 64, 430, 250,
                ihkaBusy ? 'WAITING FOR IHKA' : ihkaLocked ? 'LOCKED · RECOVERY' :
                    ihkaArmed ? 'ARMED' : 'DISARMED',
                ihkaBusy || ihkaLocked ? 'warning' : ihkaArmed ? 'available' : 'waiting');
            cv.text(ihkaBusy ? 'Awaiting positive ECU response…' :
                ihkaLockReason || ihkaLastResult, 340, 450, 17,
                ihkaBusy || ihkaLocked ? t.warn : t.text);
            drawNotice(cv, t, 64, 486,
                'Touch the scale · 500 ms debounce · slider locks until positive IHKA response · parked testing only',
                'warning');
        }

        function drawSomeipExplorer(cv, t) {
            drawPanel(cv, t, 'SOME/IP catalog explorer');
            if (!catalogAnalysis) {
                cv.text('No catalog has been analyzed yet.', 64, 150, 28, t.dim);
                cv.text('Open Catalog grabber and capture someip-interfaces.json to get started.', 64, 198, 21, t.dim);
                cv.text('The explorer is schema-tolerant and reports raw keys, paths, and identifiers.', 64, 244, 19, t.dim);
                return;
            }
            const s = catalogAnalysis.stats;
            drawSectionLabel(cv, t, 64, 112, 'JSON structure');
            drawMetric(cv, t, 64, 126, 'Objects', s.objects, '');
            drawMetric(cv, t, 270, 126, 'Arrays', s.arrays, '');
            drawMetric(cv, t, 476, 126, 'Values', s.scalarValues, '');
            drawMetric(cv, t, 682, 126, 'Depth', s.maxDepth, '');
            drawStatusPill(cv, t, 930, 126, 300, 'Candidate records: ' + catalogAnalysis.recordCount, 'available');
            cv.text('COMMON KEYS', 64, 230, 17, t.dim, { font: 'bold' });
            const keys = catalogAnalysis.commonKeys.slice(0, 10).map(x => x.key + ' (' + x.count + ')').join('   ·   ');
            cv.text(keys.slice(0, 135), 64, 264, 17, t.text);
            cv.text('DISCOVERED OBJECTS', 64, 312, 17, t.dim, { font: 'bold' });
            catalogAnalysis.records.slice(0, 5).forEach((r, i) => {
                const ids = r.identifiers.map(x => x.key + '=' + x.value).join(', ');
                cv.text((i + 1) + '. ' + String(r.label).slice(0, 52) + '  ' + (ids || r.path).slice(0, 100), 64, 348 + i * 28, 16, t.text);
            });
            cv.text('Structural overview only · IDs and meanings are not inferred, and nothing is written to the vehicle.', 64, 486, 16, t.warn);
        }

        function drawAbout(cv, t) {
            drawPanel(cv, t, 'System information');
            cv.text('2.5 Zone Climate', 64, 145, 38, t.text, { font: 'bold' });
            cv.text('Reference target: G31 LCI 520d MHEV · IHKA4 / IHKA_G05', 64, 202, 21, t.dim);
            cv.text('Build 0.1.10 · read-only SOME/IP + UDS vehicle discovery', 64, 238, 20, t.dim);

            drawSectionLabel(cv, t, 64, 294, 'Detected vehicle');
            const statusLabels = {
                waiting: 'WAITING',
                scanning: 'SCANNING ECUS',
                'reading-vin': 'READING VIN',
                identified: 'IDENTIFIED',
                discovered: 'ECUS FOUND · VIN NOT READ',
                unavailable: 'TASU UNAVAILABLE',
                error: 'IDENTIFICATION ERROR'
            };
            const profileStatus = vehicleProfile.status || 'waiting';
            drawStatusPill(cv, t, 64, 310, 330,
                statusLabels[profileStatus] || profileStatus, profileStatus === 'identified' ? 'live' :
                    profileStatus === 'error' ? 'error' : 'waiting');

            cv.text('VIN', 64, 386, 15, t.dim, { font: 'bold' });
            cv.text(vehicleProfile.vin || 'Not available', 64, 414, 23,
                vehicleProfile.vin ? t.text : t.dim);
            if (vehicleProfile.vinEcu !== null && vehicleProfile.vinEcu !== undefined) {
                cv.text('Read from ' + (ECU[vehicleProfile.vinEcu] || ('ECU 0x' + vehicleProfile.vinEcu.toString(16).toUpperCase())),
                    64, 440, 15, t.dim);
            }

            const units = vehicleProfile.units || [];
            const unitText = units.slice(0, 7).map((unit) => {
                const label = ECU[unit.address] || ('ECU 0x' + unit.address.toString(16).toUpperCase().padStart(2, '0'));
                return label + (unit.sgbd ? ' [' + unit.sgbd + ']' : '');
            }).join(' · ');
            cv.text('ECU inventory · ' + units.length + ' detected', 650, 294, 17, t.dim, { font: 'bold' });
            cv.text(unitText || 'No ECU inventory yet', 650, 330, 17, units.length ? t.text : t.dim);
            if (vehicleProfile.error) {
                cv.text(String(vehicleProfile.error).slice(0, 110), 650, 372, 15, t.warn);
            }
            cv.text('UDS: read-only discovery plus manually armed IHKA RoutineControl 0x31.', 650, 440, 15, t.dim);
            drawNotice(cv, t, 64, 486,
                'No diagnostic writes, coding, actuator routines or IHKA commands are sent', 'neutral');
        }

        function drawCatalogGrabber(cv, t) {
            drawPanel(cv, t, 'SOME/IP catalog');
            cv.text('SYSTEM FILE', 64, 116, 18, t.dim, { font: 'bold', spacing: 1 });
            cv.text(DEFAULT_SOURCE, 64, 154, 23, t.text);
            cv.text('The original file is copied unchanged to the app data directory.', 64, 202, 20, t.dim);
            if (catalogBusy) {
                cv.text('Reading and validating catalog…', 64, 282, 27, t.accent);
            } else if (!catalogResult) {
                cv.text('No catalog captured yet. Select “Grab catalog” to begin.', 64, 282, 25, t.dim);
            } else if (catalogResult.error) {
                drawStatusPill(cv, t, 64, 230, 180, 'Grab failed', 'error');
                cv.text(catalogResult.error.slice(0, 130), 64, 316, 20, t.warn);
                cv.text('Check file permissions and the source path on the head unit.', 64, 366, 19, t.dim);
            } else {
                drawStatusPill(cv, t, 64, 230, 260, 'Capture successful', 'available');
                cv.text('Size: ' + catalogResult.bytes + ' bytes', 64, 304, 21, t.text);
                cv.text('Top-level entries: ' + catalogResult.rootEntries, 64, 340, 21, t.text);
                cv.text('SHA-256: ' + catalogResult.sha256.slice(0, 32) + '…', 64, 376, 18, t.dim);
                cv.text('Saved: ' + catalogResult.outputPath, 64, 418, 17, t.text);
                cv.text('Metadata: ' + catalogResult.metadataPath, 64, 450, 17, t.dim);
            }
            drawNotice(cv, t, 64, 486, 'Read-only operation · the source file is never modified', 'neutral');
        }

        async function runCatalogGrab() {
            if (catalogBusy) return;
            catalogBusy = true;
            catalogResult = null;
            await render();
            try {
                catalogResult = grabCatalog({ destDir: ctx.dataDir, sourcePath: DEFAULT_SOURCE });
                log.info('SOME/IP catalog copied: ' + catalogResult.bytes + ' bytes, sha256=' + catalogResult.sha256);
            } catch (error) {
                catalogResult = { error: String(error && error.message || error) };
                log.warn('SOME/IP catalog grab failed: ' + catalogResult.error);
            } finally {
                catalogBusy = false;
                await render();
            }
        }

        async function render() {
            const theme = mgu22Theme;
            const cv = ctx.canvas(W, H).clear(theme.bg);
            if (page === 0) drawRear(cv, theme);
            else if (page === 1) drawStatus(cv, theme);
            else if (page === 2) drawAbout(cv, theme);
            else if (page === 3) drawCatalogGrabber(cv, theme);
            else if (page === 4) drawSomeipExplorer(cv, theme);
            else drawIhkaActuator(cv, theme);
            G.frame(cv, theme, PAGES, page);
            await ui.image('MAIN_GFX', cv);
        }

        function setPage(next) {
            page = (next + PAGES.length) % PAGES.length;
            ui.text('BTN_PAGE', 'Next page');
            ui.text('BTN_PAGE_PREV', 'Previous page');
            return render();
        }


        async function initIhkaTransport() {
            try {
                await ihkaActuator.init();
                ihkaTransportStatus = ihkaActuator.diag.available ? 'available' : 'waiting for TASU';
            } catch (error) {
                ihkaTransportStatus = 'unavailable: ' + String(error && error.message || error);
            }
            await render();
        }

        function armIhkaTest() {
            if (ihkaBusy) return;
            // Explicit user recovery after an NRC/timeout; never unlock automatically.
            ihkaLocked = false;
            ihkaLockReason = '';
            ihkaArmed = true;
            ihkaLastResult = 'Armed. Select a temperature on the scale.';
            log.warn('IHKA test armed by user; target ECU 0x78, routine A122/17');
            return render();
        }

        function updateIhkaTemperatureFromX(x) {
            if (ihkaBusy || ihkaLocked) return;
            const left = 120, right = 1020;
            const ratio = Math.max(0, Math.min(1, (x - left) / (right - left)));
            const halfDegreeIndex = Math.round(ratio * 24);
            ihkaTemperatureC = 16 + halfDegreeIndex * 0.5;
            ihkaLastResult = 'Selected ' + ihkaTemperatureC.toFixed(1) + ' °C';
            render();
        }

        function scheduleIhkaTemperature() {
            if (ihkaDebounce !== null) clearTimeout(ihkaDebounce);
            if (!ihkaArmed || ihkaBusy || ihkaLocked) {
                if (!ihkaArmed) ihkaLastResult = 'Press Arm IHKA test before changing temperature';
                render();
                return;
            }
            ihkaDebounce = setTimeout(() => {
                ihkaDebounce = null;
                if (!ihkaTouching) sendIhkaTemperature();
            }, 500);
        }

        async function sendIhkaTemperature() {
            if (ihkaBusy || ihkaLocked || !ihkaArmed) return;
            if (!isEligibleIhka(vehicleProfile)) {
                ihkaLastResult = 'Blocked: exact IHKA_G05 at 0x78 is required';
                await render();
                return;
            }
            const target = temperatureToPosition(ihkaTemperatureC);
            ihkaArmed = false;
            ihkaBusy = true;
            ihkaLocked = true;
            ihkaLockReason = 'Waiting for IHKA acknowledgement';
            ihkaLastResult = 'Request ' + target.temperatureC.toFixed(1) + ' °C → ' +
                target.percent + '%';
            await render();
            try {
                const result = await ihkaActuator.setPosition(vehicleProfile, target.percent);
                if (result.status === 'accepted') {
                    ihkaLocked = false;
                    ihkaLockReason = '';
                    ihkaArmed = true; // keep the slider active after a confirmed command
                    ihkaLastResult = 'Positive UDS response · requested position acknowledged';
                    ihkaOrdinaryAccepted = true;
                } else {
                    ihkaLocked = true;
                    ihkaLockReason = result.status === 'rejected' ?
                        'IHKA rejected request · NRC 0x' + result.nrc.toString(16).padStart(2, '0').toUpperCase() :
                        'No positive IHKA response · manual recovery required';
                    ihkaLastResult = ihkaLockReason;
                }
                log.info('IHKA temperature request ' + target.temperatureC + ' °C: ' + JSON.stringify(result));
            } catch (error) {
                ihkaLocked = true;
                ihkaLockReason = 'Request failed · manual recovery required';
                ihkaLastResult = ihkaLockReason + ': ' + String(error && error.message || error);
                log.warn('IHKA temperature request: ' + ihkaLastResult);
            } finally {
                ihkaBusy = false;
                await render();
            }
        }

        async function sendIhkaPosition(position) {
            if (ihkaBusy || ihkaLocked) return;
            if (!ihkaArmed) {
                ihkaLastResult = 'Blocked: press Arm IHKA test first';
                await render();
                return;
            }
            ihkaArmed = false;
            if (position === 'SYNC' && !ihkaOrdinaryAccepted) {
                ihkaLastResult = 'SYNC blocked: first obtain a positive response for 0%, 35% or 70%';
                await render();
                return;
            }
            if (!isEligibleIhka(vehicleProfile)) {
                ihkaLastResult = 'Blocked: discovered IHKA at 0x78 is required';
                await render();
                return;
            }
            ihkaBusy = true;
            ihkaLocked = true;
            ihkaLockReason = 'Waiting for IHKA acknowledgement';
            ihkaLastResult = 'Request: ' + (position === 'SYNC' ? 'SYNC' : position + '%');
            await render();
            try {
                const result = await ihkaActuator.setPosition(vehicleProfile, position);
                if (result.status === 'accepted') {
                    ihkaLocked = false;
                    ihkaLockReason = '';
                    if (position !== 'SYNC') ihkaOrdinaryAccepted = true;
                    ihkaLastResult = 'ECU positive response · ' + result.bytes.map((b) => b.toString(16).padStart(2, '0').toUpperCase()).join(' ');
                } else if (result.status === 'rejected') {
                    ihkaLocked = true;
                    ihkaLockReason = 'IHKA rejected request · manual recovery required';
                    ihkaLastResult = 'ECU negative response · NRC 0x' + result.nrc.toString(16).padStart(2, '0').toUpperCase();
                } else {
                    ihkaLocked = true;
                    ihkaLockReason = 'No positive IHKA response · manual recovery required';
                    ihkaLastResult = 'No valid ECU response · ' + result.status;
                }
                log.info('IHKA RoutineControl result: ' + JSON.stringify(result));
            } catch (error) {
                ihkaLocked = true;
                ihkaLockReason = 'Request failed · manual recovery required';
                ihkaLastResult = 'Request failed: ' + String(error && error.message || error);
                log.warn('IHKA RoutineControl: ' + ihkaLastResult);
            } finally {
                ihkaBusy = false;
                await render();
            }
        }

        function startVehicleIdentification() {
            if (vehicleScanStarted) return;
            vehicleScanStarted = true;
            identifyVehicle(ReadOnlyDiag, signals, log, (profile) => {
                vehicleProfile = profile;
            }).then((profile) => {
                vehicleProfile = profile;
                log.info('vehicle profile: ' + profile.status +
                    ', ECUs=' + profile.units.length +
                    (profile.vin ? ', VIN=' + profile.vin : ''));
            }).catch((error) => {
                vehicleProfile.status = 'error';
                vehicleProfile.error = String(error && error.message || error);
                log.warn('vehicle profile: ' + vehicleProfile.error);
            });
        }

        startVehicleIdentification();
        initIhkaTransport();

        ui.onClick('BTN_PAGE', () => setPage(page + 1));
        ui.onClick('BTN_PAGE_PREV', () => setPage(page - 1));
        ui.onClick('BTN_GRAB_CATALOG', runCatalogGrab);
        ui.onClick('BTN_IHKA_ARM', armIhkaTest);
        ui.onClick('BTN_IHKA_SYNC', () => sendIhkaPosition('SYNC'));
        ctx.onTab((index) => { if (index !== page) setPage(index); });
        ctx.onTouch((phase, x, y) => {
            if (page !== 5) return false;
            if (phase === 1) {
                if (y < 285 || y > 350 || ihkaBusy || ihkaLocked) return false;
                ihkaTouching = true;
                updateIhkaTemperatureFromX(x);
                return true;
            }
            if (!ihkaTouching) return false;
            if (phase === 2) {
                updateIhkaTemperatureFromX(x);
                return true;
            }
            if (phase === 3) {
                updateIhkaTemperatureFromX(x);
                ihkaTouching = false;
                scheduleIhkaTemperature();
                return true;
            }
            return true;
        });
        ctx.loop('MAIN', 4, render);
        render().then(() => log.info('2.5 Zone Climate ready (read-only monitor + manually armed IHKA routine test)'))
            .catch((error) => log.warn('first render: ' + (error && error.message || error)));
    }
});
