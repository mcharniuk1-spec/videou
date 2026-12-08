import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { SpreadsheetFile, Workbook } from '@oai/artifact-tool';

const NAVY = '#0D1B32';
const AMBER = '#FFC247';
const PERCENT = '0.0%';
const excelDate = (value) => (Date.parse(value.replace(' ', 'T') + 'Z') / 86_400_000) + 25_569;

function addTable(workbook, name, tableName, columns, rows) {
  const sheet = workbook.worksheets.add(name);
  const width = columns.length;
  assert(rows.length && rows.every((row) => row.length === width));
  const used = sheet.getRangeByIndexes(0, 0, rows.length + 1, width);
  used.values = [columns.map(([label]) => label), ...rows];
  const table = sheet.tables.add(used.address.split('!').at(-1), true, tableName);
  table.style = 'TableStyleMedium2';
  sheet.showGridLines = false;
  sheet.freezePanes.freezeRows(1);
  sheet.tabColor = NAVY;
  columns.forEach(([, columnWidth, format], index) => {
    sheet.getRangeByIndexes(0, index, 1, 1).format.columnWidth = columnWidth;
    if (format) sheet.getRangeByIndexes(1, index, rows.length, 1).setNumberFormat(format);
  });
  const headers = sheet.getRangeByIndexes(0, 0, 1, width);
  headers.format.fill = NAVY;
  headers.format.font.color = AMBER;
  headers.format.font.bold = true;
  headers.format.rowHeight = 34;
  headers.format.wrapText = true;
  return sheet;
}

function channelAudit(workbook, { uploads, stories, cohorts }) {
  assert.equal(uploads.length, 49);
  assert.equal(stories.length, 100);
  const uploadSheet = addTable(workbook, 'Випуски', 'ChannelUploads', [
    ['№', 7, '@'], ['Тема', 23], ['Видання', 22], ['Назва в YouTube', 56], ['YouTube ID', 15], ['Посилання на Short', 38],
    ['Опубліковано, UK', 23, 'dd/mm/yyyy hh:mm'], ['Тривалість, с', 12, '0'], ['Видимість', 12], ['Повтор сюжету', 14],
    ['Перегляди', 13, '#,##0'], ['Активні перегляди', 16, '#,##0'], ['Залишились дивитися', 16, PERCENT],
    ['Прогорнули', 14, PERCENT], ['Середній відсоток перегляду', 17, PERCENT], ['Середній час перегляду', 17],
    ['Спади утримання', 48], ['Джерело графіка', 33], ['Вподобання', 13, '0'], ['Коментарі', 12, '0'],
    ['Залучені підписники', 16, '0'], ['Сповіщення Studio', 15], ['Позначки претензій', 30],
    ['Хештеги', 52], ['Публічний опис', 74], ['Зображення обкладинки', 45], ['Перетин між номерами', 47],
  ], uploads.map((r) => [
    r.story_number, r.subject, r.edition, r.title, r.id, r.url, excelDate(r.published_uk), r.duration_s, r.visibility,
    r.duplicate, r.views, r.engaged, r.stayed, 1 - r.stayed, r.avg_viewed, r.avg_view_duration, r.retention,
    r.retention_source, r.likes, r.comments, r.gained, r.notices, r.claims, r.hashtags, r.description, r.thumbnail, r.same_event_notes,
  ]));
  uploadSheet.getRange('D2:D50').format.wrapText = true;
  uploadSheet.getRange('A2:AA50').format.rowHeight = 28;
  addTable(workbook, '100 сюжетів', 'LegacyStories', [
    ['№', 8, '@'], ['Сюжет', 67], ['Публічні видання', 15, '0'], ['Публічні URL', 60], ['Покадрові матеріали V9', 18],
    ['Попередній відеофайл', 63], ['Причини зупинки перед випуском', 67],
  ], stories.map((r) => [r.number, r.subject, r.known_upload_count, r.known_upload_urls.join(' | '),
    r.v9_frame_sequence_present ? 'Є' : 'Немає', r.latest_local_export ?? null,
    r.current_release_gaps.filter((gap) => !gap.startsWith('Live Studio identity')).join(' | ')]));
  addTable(workbook, 'Порівняння', 'ChannelCohorts', [
    ['Група', 45], ['Кількість', 13, '0'], ['Медіана переглядів', 20, '#,##0.0'],
    ['Медіана активних переглядів', 23, '#,##0.0'], ['Медіана частки, що дивилась', 22, PERCENT],
    ['Медіана середнього відсотка перегляду', 26, PERCENT],
  ], Object.entries(cohorts).map(([label, values]) => [label, ...values]));
  return { sheetName: 'Випуски', range: 'A1:F7' };
}

function slate(workbook, { candidates }) {
  assert(candidates.length >= 30);
  const worksheet = addTable(workbook, 'Добірка', 'StorySlate', [
    ['Місце', 8], ['№', 8, '@'], ['Партія', 13], ['Заголовок', 61], ['Головний герой', 21], ['Дата події', 14, 'dd/mm/yyyy'],
    ['Попит /30', 14, '0'], ['Відомість /20', 14, '0'], ['Свіжість /15', 14, '0'], ['Конфлікт /15', 14, '0'],
    ['Матеріали /15', 14, '0'], ['Відповідність /5', 14, '0'], ['Підсумок /100', 15, '0'],
    ['Підтверджений кут', 78], ['Джерело факту', 50], ['Друге джерело', 50], ['Підстава оцінки попиту', 49],
    ['Права на матеріали', 42], ['Посилання про матеріали', 49], ['Примітка про актуальність і рішення', 62],
  ], candidates.map((r, i) => [i + 1, r.id, r.batch, r.title, r.subject, r.date ? excelDate(r.date + 'T00:00:00') : null,
    r.demand, r.star, r.freshness, r.conflict, r.footage, r.fit, null, r.angle, r.primary, r.secondary,
    r.demand_evidence, r.rights, r.rights_url, r.note]));
  worksheet.getRange(`D2:D${candidates.length + 1}`).format.wrapText = true;
  worksheet.getRange(`A2:T${candidates.length + 1}`).format.rowHeight = 28;
  worksheet.getRange(`M2:M${candidates.length + 1}`).formulas = candidates.map((_, i) => [`=SUM(G${i + 2}:L${i + 2})`]);
  for (const [i, r] of candidates.entries()) {
    assert.equal(worksheet.getCell(i + 1, 12).values[0][0], r.total);
  }
  return { sheetName: 'Добірка', range: 'A1:F9' };
}

const [kind, dataPath, outputPath, previewPath] = process.argv.slice(2);
const builders = { audit: channelAudit, slate };
assert(builders[kind] && dataPath && outputPath && previewPath);
const workbook = Workbook.create();
const data = JSON.parse(await fs.readFile(dataPath, 'utf8'));
const viewport = builders[kind](workbook, data);
workbook.recalculate();
const preview = await workbook.render({ ...viewport, scale: 1, format: 'png' });
await fs.writeFile(previewPath, new Uint8Array(await preview.arrayBuffer()));
await fs.mkdir(path.dirname(outputPath), { recursive: true });
await (await SpreadsheetFile.exportXlsx(workbook)).save(outputPath);
console.log(`Exported ${outputPath}`);
