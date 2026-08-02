const { chromium } = require('playwright');
const fs = require('fs');
const http = require('http');

(async () => {
  const browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();

  const logs = [];
  page.on('console', msg => {
    logs.push(`${msg.type()}: ${msg.text()}`);
    if (msg.type() === 'error') {
      console.log('BROWSER ERROR:', msg.text());
      try {
        const location = msg.location();
        console.log(`URL: ${location.url}, Line: ${location.lineNumber}, Col: ${location.columnNumber}`);
      } catch (e) {}
    }
  });

  page.on('pageerror', exception => {
    logs.push(`PAGE ERROR: ${exception.stack || exception}`);
    console.log(`PAGE ERROR: ${exception.stack || exception}`);
  });

  try {
    // 0. Register user
    await new Promise((resolve) => {
      const data = JSON.stringify({ username: 'testuser99', email: 'test99@test.com', password: 'password123' });
      const req = http.request('http://localhost:8000/auth/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Content-Length': Buffer.byteLength(data) }
      }, res => {
        res.on('data', () => {});
        res.on('end', resolve);
      });
      req.on('error', resolve);
      req.write(data);
      req.end();
    });

    // 1. Get token from backend
    const token = await new Promise((resolve, reject) => {
      const data = 'username=testuser99&password=password123&grant_type=password'; 
      const req = http.request('http://localhost:8000/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'Content-Length': Buffer.byteLength(data) }
      }, res => {
        let body = '';
        res.on('data', d => body += d);
        res.on('end', () => {
          if (res.statusCode === 200) resolve(JSON.parse(body).access_token);
          else reject(new Error('Login failed: ' + body));
        });
      });
      req.on('error', reject);
      req.write(data);
      req.end();
    });

    console.log("Got token.");
    
    // 2. Set localStorage
    await page.goto('http://localhost:5173');
    await page.evaluate((token) => {
      localStorage.setItem('access_token', token);
    }, token);

    // 3. Go to chat
    await page.goto('http://localhost:5173/chat', { waitUntil: 'domcontentloaded' });
    
    console.log("Creating new chat...");
    const newChatBtn = await page.locator('button:has-text("New Chat")').first();
    if (await newChatBtn.isVisible()) {
      await newChatBtn.click();
    }
    await page.waitForTimeout(1000);
    
    console.log("Typing hello...");
    await page.fill('textarea', 'hello');
    await page.keyboard.press('Enter');
    
    console.log("Waiting 5s for stream...");
    await page.waitForTimeout(5000);
    
    console.log("Done.");
  } catch (error) {
    console.error('Test script error:', error);
  } finally {
    fs.writeFileSync('browser-logs.txt', logs.join('\n'));
    await browser.close();
  }
})();
