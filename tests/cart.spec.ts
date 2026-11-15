import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { InventoryPage } from '../pages/InventoryPage';
import { CartPage } from '../pages/CartPage';

test.describe('cart', () => {
  let inventory: InventoryPage;

  test.beforeEach(async ({ page }) => {
    const login = new LoginPage(page);
    inventory = new InventoryPage(page);
    await login.goto();
    await login.login('standard_user', 'secret_sauce');
    await expect(inventory.title).toHaveText('Products');
  });

  test('adding a product updates the badge', async () => {
    await inventory.addToCart('backpack');
    await expect(inventory.cartBadge).toHaveText('1');
  });

  test('removing a product clears the badge', async () => {
    await inventory.addToCart('backpack');
    await inventory.removeFromCart('backpack');
    await expect(inventory.cartBadge).toBeHidden();
  });

  test('cart lists the added products', async ({ page }) => {
    const cart = new CartPage(page);
    await inventory.addToCart('backpack');
    await inventory.addToCart('bikeLight');
    await inventory.openCart();
    const names = await cart.itemNames();
    expect(names.sort()).toEqual(['Sauce Labs Backpack', 'Sauce Labs Bike Light']);
  });
});