import { expect, test, type Page } from '@playwright/test';

async function chooseSentence(page: Page, id: string) {
  await page.getByRole('button', { name: 'Change sentence' }).click();
  await page.getByRole('combobox', { name: 'Choose a sentence' }).selectOption(id);
}

test.beforeEach(async ({ page }) => {
  await page.goto('/');
});

test('default analysis uses an inline sentence selector with keyboard focus management', async ({ page }) => {
  await expect(page.getByRole('button', { name: 'Minulla. Explore this word.' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Choose a sentence. Notice more.' })).toHaveCount(0);
  const change = page.getByRole('button', { name: 'Change sentence' });
  await change.click();
  const selector = page.getByRole('combobox', { name: 'Choose a sentence' });
  await expect(selector).toBeFocused();
  await expect(page.getByRole('button', { name: 'Minulla. Explore this word.' })).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Select a word to explore' })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(selector).toHaveCount(0);
  await expect(change).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('combobox', { name: 'Choose a sentence' })).toBeFocused();
  await page.getByRole('combobox', { name: 'Choose a sentence' }).selectOption('waiting-for-you');
  await expect(page.getByRole('button', { name: 'Odotan. Explore this word.' })).toBeVisible();
  await expect(page.getByRole('combobox')).toHaveCount(0);
  await expect(change).toBeFocused();
});

test('selection does not move the sentence or lower panel and hides the instructions', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name === 'mobile', 'Desktop composition assertion');
  const position = async () => page.evaluate(() => ({
    sentence: document.querySelector('.sentence-words')!.getBoundingClientRect().y,
    lower: document.querySelector('.lower-zone')!.getBoundingClientRect().y,
    upperHeight: document.querySelector('.upper-zone')!.getBoundingClientRect().height
  }));
  const initial = await position();
  await expect(page.getByRole('heading', { name: 'Select a word to explore' })).toBeVisible();
  await expect(page.locator('#word-instruction')).toBeVisible();
  await page.getByRole('button', { name: 'Minulla. Explore this word.' }).click();
  await expect(page.getByRole('heading', { name: 'Select a word to explore' })).toHaveCount(0);
  await expect(page.locator('#word-instruction')).toHaveCount(0);
  expect(await position()).toEqual(initial);
  await page.getByRole('button', { name: 'kissaa.. Explore this word.' }).click();
  expect(await position()).toEqual(initial);
  await page.getByRole('button', { name: 'Clear word selection' }).click();
  expect(await position()).toEqual(initial);
  await expect(page.getByRole('heading', { name: 'Select a word to explore' })).toBeVisible();
  await expect(page.locator('#word-instruction')).toBeVisible();
});

test('only the clear selection button dismisses the current explanation', async ({ page }) => {
  const word = page.getByRole('button', { name: 'kaksi. Explore this word.' });
  await word.click();
  await expect(word).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#quick-gloss')).toBeVisible();
  await page.locator('.primary .detail-block p').first().click();
  await expect(word).toHaveAttribute('aria-pressed', 'true');
  await page.locator('.sentence-stage').click({ position: { x: 10, y: 10 } });
  await expect(word).toHaveAttribute('aria-pressed', 'true');
  await expect(page.locator('#quick-gloss')).toBeVisible();
  const clear = page.getByRole('button', { name: 'Clear word selection' });
  await expect(page.locator('.sentence-toolbar .clear-selection')).toBeVisible();
  await expect(page.locator('#quick-gloss .clear-selection')).toHaveCount(0);
  await clear.click();
  await expect(word).toHaveAttribute('aria-pressed', 'false');
  await expect(page.locator('#quick-gloss')).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Word detail' })).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Beyond the word' })).toHaveCount(0);
});

test('change sentence is a pencil button beside the final word', async ({ page }) => {
  const button = page.getByRole('button', { name: 'Change sentence' });
  await expect(button).toHaveAttribute('title', 'Change sentence');
  await expect(button.locator('svg')).toBeVisible();
  expect(await button.evaluate((element) => element.childNodes.length)).toBe(1);
  const buttonBox = await button.boundingBox();
  const finalWordBox = await page.locator('.word-unit').last().boundingBox();
  expect(buttonBox).not.toBeNull();
  expect(finalWordBox).not.toBeNull();
  expect(buttonBox!.x).toBeGreaterThanOrEqual(finalWordBox!.x + finalWordBox!.width);
  expect(buttonBox!.y).toBeLessThan(finalWordBox!.y + finalWordBox!.height);
  expect(buttonBox!.y + buttonBox!.height).toBeGreaterThan(finalWordBox!.y);
  const style = await button.evaluate((element) => ({
    background: getComputedStyle(element).backgroundColor,
    border: getComputedStyle(element).borderStyle,
    radius: getComputedStyle(element).borderRadius
  }));
  expect(style.background).not.toBe('rgba(0, 0, 0, 0)');
  expect(style.border).toBe('solid');
  expect(style.radius).toBe('50%');
});

test('selected-word gloss is stable and only disappears during sentence selection', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name === 'mobile', 'Desktop composition assertion');
  const word = page.getByRole('button', { name: 'kaksi. Explore this word.' });
  await word.click();
  const gloss = page.getByRole('region', { name: 'Quick meaning of kaksi' });
  await expect(gloss).toBeVisible();
  await expect(gloss).toContainText('two');
  await expect(page.getByRole('heading', { name: 'Word detail' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Beyond the word' })).toBeVisible();
  await expect(word).toHaveClass(/selected/);
  await page.keyboard.press('Escape');
  await expect(gloss).toBeVisible();
  await expect(word).toBeFocused();
  await page.locator('.primary .detail-block p').first().click();
  await expect(gloss).toBeVisible();
  await page.getByRole('button', { name: 'kissaa.. Explore this word.' }).click();
  await expect(page.getByRole('region', { name: 'Quick meaning of kissaa.' })).toContainText('cat (with a number)');
  await expect(word).toHaveClass(/related/);
  await expect(page.getByRole('button', { name: 'Close quick meaning' })).toHaveCount(0);
  await page.getByRole('button', { name: 'Change sentence' }).click();
  await expect(page.locator('#quick-gloss')).toHaveCount(0);
  await expect(page.getByRole('combobox', { name: 'Choose a sentence' })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.locator('#quick-gloss')).toHaveCount(0);
  expect(await page.evaluate(() => document.documentElement.scrollHeight <= window.innerHeight)).toBe(true);
});

test('reserved gloss area does not overlap the sentence or translation', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name === 'mobile', 'Desktop composition assertion');
  await page.setViewportSize({ width: 1024, height: 768 });
  await page.getByRole('button', { name: 'kaksi. Explore this word.' }).click();
  const box = await page.locator('#quick-gloss').boundingBox();
  const wordBox = await page.getByRole('button', { name: 'kaksi. Explore this word.' }).boundingBox();
  const translationBox = await page.locator('.full-sentence').boundingBox();
  expect(box).not.toBeNull();
  expect(wordBox).not.toBeNull();
  expect(translationBox).not.toBeNull();
  expect(box!.y).toBeGreaterThanOrEqual(wordBox!.y + wordBox!.height);
  expect(box!.y + box!.height).toBeLessThanOrEqual(translationBox!.y);
  expect(await page.evaluate(() => document.documentElement.scrollHeight <= window.innerHeight)).toBe(true);
  await page.getByRole('button', { name: 'Minulla. Explore this word.' }).click();
  await page.getByRole('button', { name: 'Beginner level, A1-A2' }).click();
  await expect(page.getByRole('region', { name: 'Quick meaning of Minulla' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Word detail' })).toBeVisible();
});

test('jargon explanations are hover-only and use the top layer', async ({ page }) => {
  await page.getByRole('button', { name: 'Minulla. Explore this word.' }).click();
  const term = page.locator('.grammar-term .term-label');
  const explanation = page.getByRole('tooltip').filter({ hasText: 'A word ending that shows a role, such as location, possession, or direction.' });
  await expect(explanation).not.toBeVisible();
  await term.hover();
  await expect(explanation).toBeVisible();
  expect(await explanation.evaluate((element) => element.matches(':popover-open'))).toBe(true);
  const tooltipBox = await explanation.boundingBox();
  const panelBox = await page.locator('.primary').boundingBox();
  expect(tooltipBox).not.toBeNull();
  expect(panelBox).not.toBeNull();
  expect(tooltipBox!.x).toBeGreaterThanOrEqual(0);
  expect(tooltipBox!.x + tooltipBox!.width).toBeLessThanOrEqual(await page.evaluate(() => window.innerWidth));
  expect(tooltipBox!.y).toBeGreaterThanOrEqual(0);
  expect(tooltipBox!.y + tooltipBox!.height).toBeLessThan(panelBox!.y + panelBox!.height);
  await term.click();
  await page.mouse.move(0, 0);
  await expect(explanation).not.toBeVisible();
  await term.focus();
  await expect(explanation).not.toBeVisible();
  await page.keyboard.press('Enter');
  await expect(explanation).not.toBeVisible();
  await expect(page.getByRole('region', { name: 'Quick meaning of Minulla' })).toBeVisible();
});

test('larger interface typography preserves the main sentence size', async ({ page }) => {
  await page.getByRole('button', { name: 'Minulla. Explore this word.' }).click();
  const sizes = await page.evaluate(() => ({
    sentence: parseFloat(getComputedStyle(document.querySelector('.word-button')!).fontSize),
    level: parseFloat(getComputedStyle(document.querySelector('.level-label')!).fontSize),
    panel: parseFloat(getComputedStyle(document.querySelector('.detail-block p')!).fontSize),
    gloss: parseFloat(getComputedStyle(document.querySelector('.quick-gloss strong')!).fontSize)
  }));
  expect(sizes.sentence).toBeGreaterThanOrEqual(26.4);
  expect(sizes.sentence).toBeLessThanOrEqual(42.4);
  expect(sizes.level).toBeGreaterThanOrEqual(12.8);
  expect(sizes.panel).toBeGreaterThanOrEqual(13.4);
  expect(sizes.gloss).toBeGreaterThanOrEqual(14.4);
});

test('short desktop viewports keep the page within the screen', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name === 'mobile', 'Desktop composition assertion');
  await page.setViewportSize({ width: 1280, height: 720 });
  await chooseSentence(page, 'waiting-for-you');
  await page.getByRole('button', { name: 'Odotan. Explore this word.' }).click();
  await page.getByRole('button', { name: 'Advanced level, C1-C2' }).click();
  expect(await page.evaluate(() => document.documentElement.scrollHeight <= window.innerHeight)).toBe(true);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  expect(await page.locator('.primary').evaluate((element) => element.scrollHeight >= element.clientHeight)).toBe(true);
});

test('level persists and gates advanced notes and examples', async ({ page }) => {
  await chooseSentence(page, 'waiting-for-you');
  await page.getByRole('button', { name: 'Odotan. Explore this word.' }).click();
  await expect(page.getByText('The lexical government of odottaa selects a partitive object, including when the wait is complete in real-world terms.')).toHaveCount(0);
  await page.getByRole('button', { name: 'Advanced level, C1-C2' }).click();
  await expect(page.getByText('The lexical government of odottaa selects a partitive object, including when the wait is complete in real-world terms.')).toBeVisible();
  await expect(page.getByText('The pronominal partitive singular sinua is selected by odottaa rather than by an incomplete action reading.')).toHaveCount(0);
  await page.reload();
  await expect(page.getByRole('button', { name: 'Advanced level, C1-C2' })).toHaveAttribute('aria-pressed', 'true');
  await expect(page.getByRole('button', { name: 'Minulla. Explore this word.' })).toBeVisible();
  await chooseSentence(page, 'waiting-for-you');
  await page.getByRole('button', { name: 'Odotan. Explore this word.' }).click();
  await expect(page.getByText('The lexical government of odottaa selects a partitive object, including when the wait is complete in real-world terms.')).toBeVisible();
});

test('idiom brackets follow selection and coexist with grammar relationships', async ({ page }) => {
  await chooseSentence(page, 'find-out');
  const firstWord = page.getByRole('button', { name: 'Otan. Explore this word.' });
  const secondWord = page.getByRole('button', { name: 'selvää. Explore this word.' });
  await expect(page.locator('.bracket')).toHaveCount(0);
  await firstWord.click();
  await expect(firstWord.locator('.bracket.left')).toHaveText('[');
  await expect(secondWord.locator('.bracket.right')).toHaveText(']');
  await expect(firstWord).toHaveClass(/selected/);
  await expect(secondWord).toHaveClass(/related/);
  await expect(page.getByRole('heading', { name: 'Phrase meaning' })).toBeVisible();
  await expect(page.locator('.idiom-label')).toHaveText('ottaa selvää = to find out');
  await expect(page.getByRole('button', { name: 'Highlight the whole phrase' })).toHaveCount(0);
  await secondWord.click();
  await expect(firstWord.locator('.bracket.left')).toHaveText('[');
  await expect(secondWord.locator('.bracket.right')).toHaveText(']');
  await expect(secondWord).toHaveClass(/selected/);
  await expect(firstWord).toHaveClass(/related/);
  await page.getByRole('button', { name: 'asiasta.. Explore this word.' }).click();
  await expect(page.locator('.bracket')).toHaveCount(0);
  await expect(page.getByRole('heading', { name: 'Phrase meaning' })).toHaveCount(0);
});

test('spoken Finnish input shows its standard equivalent and word correspondences', async ({ page }) => {
  await chooseSentence(page, 'spoken-shopping');
  await expect(page.locator('.sentence-words')).toHaveText('Mä meen kauppaan.');
  await expect(page.locator('.standard-finnish')).toContainText('Standard Finnish');
  await expect(page.locator('.standard-finnish')).toContainText('Minä menen kauppaan.');
  await page.getByRole('button', { name: 'Mä. Explore this word.' }).click();
  await expect(page.getByRole('heading', { name: 'Standard written form' })).toBeVisible();
  await expect(page.locator('.spoken-word')).toContainText('minä');
  await expect(page.locator('.spoken-word')).toContainText('in standard Finnish');
  await page.getByRole('button', { name: 'meen. Explore this word.' }).click();
  await expect(page.locator('.spoken-word')).toContainText('menen');
  await page.getByRole('button', { name: 'Intermediate level, B1-B2' }).click();
  await expect(page.locator('.spoken-block')).toContainText('In meen, the middle n disappears');
});

test('error sentences show the marked word and its rationale', async ({ page }) => {
  await chooseSentence(page, 'shop-error');
  const errorWord = page.getByRole('button', { name: 'kaupassa., contains an error. Explore this word.' });
  await expect(errorWord).toHaveClass(/error/);
  await errorWord.click();
  await expect(page.locator('.correction-line strong')).toHaveText('kauppaan');
  await expect(page.getByText(/Use kauppaan instead of kaupassa/)).toBeVisible();
});

test('mobile exposes both panels and keeps inline sentence selection usable', async ({ page }, testInfo) => {
  test.skip(testInfo.project.name !== 'mobile', 'Mobile-only layout assertion');
  await chooseSentence(page, 'coming-soon');
  await page.getByRole('button', { name: 'Minä. Explore this word.' }).click();
  await expect(page.getByRole('region', { name: 'Quick meaning of Minä' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Word detail' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Beyond the word' })).toBeVisible();
  await expect(page.locator('.spoken-word')).toContainText('mä');
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  const order = await page.evaluate(() => ['.sentence-zone', '.lower-zone', '.upper-zone'].map((selector) => document.querySelector(selector)!.getBoundingClientRect().top));
  expect(order[0]).toBeLessThan(order[1]);
  expect(order[1]).toBeLessThan(order[2]);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('region', { name: 'Quick meaning of Minä' })).toBeVisible();
  await expect(page.getByRole('heading', { name: 'Word detail' })).toBeVisible();
  await page.getByRole('button', { name: 'Change sentence' }).click();
  await expect(page.getByRole('combobox', { name: 'Choose a sentence' })).toBeVisible();
  await expect(page.locator('#quick-gloss')).toHaveCount(0);
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
});
