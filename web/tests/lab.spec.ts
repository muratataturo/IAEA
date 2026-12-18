import { expect, test, type Page } from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
import { readFile } from 'node:fs/promises'
import expected from '../src/generated/expected.json' with { type: 'json' }
import inputs from '../src/generated/constants.json' with { type: 'json' }

async function exported(page: Page, option: RegExp) {
  await page.locator('.export').click()
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.locator('.dropdown button').filter({ hasText: option }).click(),
  ])
  return readFile(await download.path(), 'utf8')
}

test('the browser and Python agree on every exported field', async ({ page }) => {
  for (const reference of expected) {
    const params = new URLSearchParams({ lang: 'en' })
    for (const key of Object.keys(inputs.initial))
      params.set(key, String(reference[key as keyof typeof reference]))
    await page.goto('./?' + params)
    const [actual] = JSON.parse(await exported(page, /json/))
    expect(Object.keys(actual).sort()).toEqual(Object.keys(reference).sort())
    for (const [key, value] of Object.entries(reference))
      expect(actual[key], key).toBeCloseTo(value, 7)
  }
})

test('pin, compare, export, share, restore, and minimize drag', async ({ page }) => {
  await page.goto('./?lang=ja')
  await expect(page.getByTestId('headline')).toHaveText('875.6')
  await expect(page.getByTestId('required_thrust_n')).toContainText('39.28')
  await page.locator('.compare-toggle').click()
  const mach = page.locator('[data-field=mach] input[type=number]')
  await mach.fill('0.75')
  await mach.blur()
  await expect(page.getByTestId('headline')).not.toHaveText('875.6')
  await expect(page.locator('table')).toContainText('0.820')
  const [current, base] = JSON.parse(await exported(page, /json/))
  expect([current.mach, base.mach]).toEqual([0.75, 0.82])
  const csv = await exported(page, /グラフデータ/)
  expect(csv.trim().split('\n')).toHaveLength(102)
  expect(csv).toContain('pinned_required_thrust_n')
  await page.getByRole('button', { name: 'リンクを共有' }).click()
  const shared = await page.getByRole('textbox', { name: 'URL' }).inputValue()
  await page.goto(shared)
  await expect(mach).toHaveValue('0.750')
  await expect(page.locator('.compare-toggle')).toHaveAttribute('aria-pressed', 'true')
  await page.locator('.comparison .textbutton').click()
  await expect(mach).toHaveValue('0.820')
  await page.locator('.minimum button').click()
  await expect(mach).toHaveValue('0.661')
  await page.locator('.chart').press('ArrowRight')
  await expect(mach).toHaveValue('0.662')
  await page.locator('.chart').click({ position: { x: 180, y: 130 } })
  await expect(mach).not.toHaveValue('0.662')
  await page.locator('.segmented button').last().click()
  await page.locator('.chart').press('End')
  await expect(page.locator('[data-field=altitude_m] input[type=number]')).toHaveValue('15000')
  await page.locator('.adjustments .textbutton').click()
  await expect(mach).toHaveValue('0.820')
  await page.locator('.guide').click()
  await expect(page.getByRole('dialog')).toContainText('U.S. Standard Atmosphere')
  await page.keyboard.press('Escape')
  await expect(page.getByRole('dialog')).toHaveCount(0)
})

test('altitude units, all layers, chart CSV, language switch and return to cruise', async ({
  page,
}) => {
  await page.goto('./?view=atmosphere&alt=500&lang=ja')
  await expect(page.getByTestId('pressure_pa')).toContainText('95,461')
  await page.locator('.language').click()
  await expect(page.locator('html')).toHaveAttribute('lang', 'en')
  const layerButtons = page.locator('.levels button')
  for (let i = 0; i < 7; i++) {
    await layerButtons.nth(i).click()
    await expect(layerButtons.nth(i)).toHaveAttribute('aria-pressed', 'true')
  }
  await page.getByRole('combobox').selectOption('pressure_pa')
  await page.locator('.chart').press('End')
  await expect(page.getByTestId('pressure_pa')).toContainText('0.3734')
  const csv = await exported(page, /Chart data/)
  expect(csv.trim().split('\n')).toHaveLength(862)
  await page.getByRole('button', { name: 'Sea level' }).click()
  await page.getByRole('button', { name: 'Use in cruise analysis' }).click()
  await expect(page.locator('[data-field=altitude_m] input[type=number]')).toHaveValue('0')
})

test('clamps shared inputs and preserves wing area for AircraftPlot', async ({ page }) => {
  await page.goto('./?lang=en&mass_kg=NaN&mach=2&span_m=40&area_m2=120&source=a320_dist')
  await expect(page.locator('[data-field=mach] input[type=number]')).toHaveValue('0.900')
  const link = new URL((await page.locator('.cross').getAttribute('href'))!)
  expect(link.pathname).toEqual('/AircraftPlot/')
  expect(link.searchParams.get('model')).toBe('a320_dist')
  expect(link.searchParams.get('span')).toEqual('40')
  expect(Number(link.searchParams.get('root'))).toEqual(5)
  const mass = page.locator('[data-field=mass_kg] input[type=number]')
  await mass.fill('-1')
  await expect(page.getByRole('alert')).toBeVisible()
  await mass.blur()
  await expect(mass).toHaveValue('64000')
})

test('mobile layout fills the viewport and keyboard controls are labelled', async ({ page }) => {
  for (const width of [320, 390, 768, 1024, 1440]) {
    await page.setViewportSize({ width, height: 820 })
    await page.goto('./?lang=ja')
    await expect(page.getByTestId('headline')).toBeVisible()
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(
      width,
    )
    if (width < 850)
      expect((await page.locator('.overview').boundingBox())!.width).toBeGreaterThan(width * 0.86)
  }
  const scan = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
    .analyze()
  expect(scan.violations).toEqual([])
})
