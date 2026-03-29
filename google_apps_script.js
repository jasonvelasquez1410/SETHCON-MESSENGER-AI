/**
 * GOOGLE APPS SCRIPT FOR SETHCON LEAD CAPTURE
 * 
 * Instructions:
 * 1. Open a Google Sheet under your sethcon Gmail.
 * 2. Go to Extensions > Apps Script.
 * 3. Delete any code there and paste this code.
 * 4. Click 'Save' and give it a name like 'SETHCON Lead Webhook'.
 * 5. Click 'Deploy' > 'New Deployment'.
 * 6. Select Type: 'Web App'.
 * 7. Set 'Execute As': Me (jasonvelasquez.sethcon@gmail.com).
 * 8. Set 'Who has access': 'Anyone'.
 * 9. Click 'Deploy' and copy the 'Web App URL'.
 */

function doPost(e) {
  try {
    var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
    var data = JSON.parse(e.postData.contents);
    var payload = data.payload;
    
    // Append a new row with the lead data
    sheet.appendRow([
      payload.timestamp,
      payload.client_name,
      payload.contact_info,
      payload.service_category,
      payload.requirement,
      payload.desired_ai_role,
      payload.status
    ]);
    
    return ContentService.createTextOutput(JSON.stringify({"result":"success", "message":"Lead logged successfully"}))
      .setMimeType(ContentService.MimeType.JSON);
      
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({"result":"error", "message": err.toString()}))
      .setMimeType(ContentService.MimeType.JSON);
  }
}

function doGet(e) {
  var action = e.parameter.action;
  
  if (action === "read") {
    try {
      var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
      var rows = sheet.getDataRange().getValues();
      var leads = [];
      
      // Skip header row if exists
      for (var i = 1; i < rows.length; i++) {
        var row = rows[i];
        leads.push({
          id: "sheet_" + i,
          type: "sheet_lead",
          customer_name: row[1] + " (Sheet)",
          contact_info: row[2],
          last_message: "Requirement: " + row[4],
          history: [{from: "Client", text: row[4]}],
          updated_time: new Date(row[0]).toISOString() || new Date().toISOString(),
          unread: false,
          status: row[6], // Existing HOT/WARM/COLD
          stage: row[6] || "DISCOVERED" // Use status as default stage
        });
      }
      
      return ContentService.createTextOutput(JSON.stringify({"status":"success", "leads": leads}))
        .setMimeType(ContentService.MimeType.JSON);
    } catch (err) {
      return ContentService.createTextOutput(JSON.stringify({"status":"error", "message": err.toString()}))
        .setMimeType(ContentService.MimeType.JSON);
    }
  }

  if (action === "update_stage") {
    try {
      var sheet = SpreadsheetApp.getActiveSpreadsheet().getSheets()[0];
      var rowIndex = parseInt(e.parameter.row_index);
      var stage = e.parameter.stage;
      
      // Add 1 to rowIndex because sheets are 1-indexed and we skipped header (row 1)
      // Wait, "sheet_i" is i, and rows start at index 0. i=1 is row 2.
      // So rowIndex + 1 is the correct row in the sheet.
      sheet.getRange(rowIndex + 1, 7).setValue(stage); // Column 7 is 'status/stage'
      
      return ContentService.createTextOutput(JSON.stringify({"status":"success", "message": "Stage updated"}))
        .setMimeType(ContentService.MimeType.JSON);
    } catch (err) {
      return ContentService.createTextOutput(JSON.stringify({"status":"error", "message": err.toString()}))
        .setMimeType(ContentService.MimeType.JSON);
    }
  }
  
  return ContentService.createTextOutput("SETHCON Webhook is Active. Use ?action=read to fetch leads.");
}
