import {chromium} from 'file:///C:/Users/A/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright/index.mjs';
import {fileURLToPath} from 'node:url';
import {mkdir} from 'node:fs/promises';
import assert from 'node:assert/strict';

const directory = new URL('qa/articles/', import.meta.url);
await mkdir(directory, {recursive:true});
const browser = await chromium.launch({channel:'chrome', headless:true});
try {
  for (const width of [360, 768, 1024, 1280, 1440]) {
    const page = await browser.newPage({viewport:{width, height:900}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    for (const lang of ['sq','en','de']) {
      const suffix = lang === 'sq' ? '' : '-' + lang;
      await page.goto(new URL('site/index' + suffix + '.html', import.meta.url).href);
      if (await page.locator('.menu-toggle').isVisible()) await page.locator('.menu-toggle').click();
      await page.locator('#main-nav a[href="articles' + suffix + '.html"]').click({timeout:4000});
      assert.equal(await page.locator('.journal-topic h3 a').count(),20);
      await page.locator('.journal-jumps a[href="#branding"]').click();
      assert.equal(new URL(page.url()).hash,'#branding');
      await page.locator('#branding h3 a').first().click();
      await page.locator('.journal-cover img').evaluate(img => img.decode());
      assert.equal(await page.locator('.journal-crumb .journal-icon').count(),1);
      assert.equal(await page.locator('.journal-story p').count(),3);
      assert.equal(await page.locator('.journal-related a').count(),4);
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      if (lang === 'en' && [360,1440].includes(width)) {
        await page.screenshot({path:fileURLToPath(new URL('detail-'+width+'.png',directory))});
      }
      if (await page.locator('.menu-toggle').isVisible()) await page.locator('.menu-toggle').click();
      await page.locator('.languages a[lang="' + (lang === 'en' ? 'de' : 'en') + '"]').click();
      assert.ok(new URL(page.url()).pathname.includes('article-brand-positioning-'));
      await page.locator('.journal-crumb a').first().click();
      await page.locator('.journal-topic img').first().evaluate(img => img.decode());
      assert.equal(await page.locator('.journal-topic img').count(),4);
      assert.equal(await page.locator('.journal-jumps .journal-icon').count(),4);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.ok(overflow <= 0, width + 'px ' + lang + ': index overflows by ' + overflow);
      if (lang === 'sq' && [360,1440].includes(width)) {
        await page.screenshot({path:fileURLToPath(new URL('index-'+width+'.png',directory))});
      }
    }
    assert.deepEqual(errors,[]);
    await page.close();
    console.log(width+' px: navigation, topic, reading and translation checks passed.');
  }
} finally { await browser.close(); }
