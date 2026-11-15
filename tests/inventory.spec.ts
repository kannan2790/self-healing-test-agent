import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { InventoryPage } from '../pages/InventoryPage';

test.describe('inventory', () => {
  let inventory: InventoryPage;

  test.beforeEach(async ({ page }) => {
    const login = new LoginPage(page);
    inventory = new InventoryPage(page);
    await login.goto();
    await login.login('standard_user', 'secret_sauce');
    await expect(inventory.title).toHaveText('Products');
  });

  test('shows 6 products', async () => {
    expect(await inventory.itemNames()).toHaveLength(6);
  });

  test('sorts by name Z to A', async () => {
    await inventory.sortBy('za');
    const names = await inventory.itemNames();
    expect(names).toHaveLength(6);
    expect(names).toEqual([...names].sort().reverse());
  });

  test('sorts by price low to high', async () => {
    await inventory.sortBy('lohi');
    const prices = await inventory.itemPrices();
    expect(prices).toHaveLength(6);
    expect(prices).toEqual([...prices].sort((a, b) => a - b));
  });
});