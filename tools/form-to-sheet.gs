/**
 * ST Green website bookings -> Google Sheet.
 * 1. Make a Google Sheet named "Website leads". Extensions > Apps Script. Paste this file.
 * 2. Deploy > New deployment > Web app. Execute as: Me. Who has access: Anyone. Copy the web app URL.
 * 3. In src/js/_head.js put that URL in FORM_ENDPOINT and run tools/build.py. Every booking adds one row.
 * (Draft 6 added the House and Roof columns. If the sheet already has a header row from Draft 5, add the two columns after Bill.)
 */
var HEADERS = ['Received', 'Name', 'WhatsApp', 'PIN', 'Area', 'Bill', 'House', 'Roof', 'Visit date', 'Visit slot', 'Source', 'Status'];

function doPost(e) {
  var lock = LockService.getScriptLock();
  lock.waitLock(10000);
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheetByName('Leads') || SpreadsheetApp.getActiveSpreadsheet().insertSheet('Leads');
    if (sheet.getLastRow() === 0) sheet.appendRow(HEADERS);
    var d = JSON.parse(e.postData.contents || '{}');
    sheet.appendRow([new Date(), d.name || '', "'" + (d.whatsapp || ''), "'" + (d.pin || ''), d.area || '', d.bill || '',
      d.house || '', d.roof || '', d.visit_date || '', d.visit_slot || '', d.source || '', 'New']);
    return ContentService.createTextOutput('ok');
  } finally {
    lock.releaseLock();
  }
}
