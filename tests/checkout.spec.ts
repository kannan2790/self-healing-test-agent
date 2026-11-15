import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { InventoryPage } from '../pages/InventoryPage';
import { CartPage } from '../pages/CartPage';
import { CheckoutPage } from '../pages/CheckoutPage';

test.describe('checkout', () => {
  let checkout: CheckoutPage;

  test.beforeEach(async ({ page }) => {
    const login = new LoginPage(page);
    const inventory = new InventoryPage(page);
    const cart = new CartPage(page);
    checkout = new CheckoutPage(page);
    await login.goto();
    await login.login('standard_user', 'secret_sauce');
    await inventory.addToCart('backpack');
    await inventory.openCart();
    await cart.checkout();
  });

  test('missing first name shows an error', async () => {
    await checkout.submitInfo('', 'Tester', 'M5V 2T6');
    await expect(checkout.error).toHaveText('Error: First Name is required');
  });

  test('shows correct totals', async () => {
    await checkout.submitInfo('Kannan', 'Tester', 'M5V 2T6');
    await expect(checkout.subtotal).toHaveText('Item total: $29.99');
    await expect(checkout.tax).toHaveText('Tax: $2.40');
    await expect(checkout.total).toHaveText('Total: $32.39');
  });

  test('completes an order', async () => {
    await checkout.submitInfo('Kannan', 'Tester', 'M5V 2T6');
    await checkout.finish();
    await expect(checkout.completeHeader).toHaveText('Thank you for your order!');
  });
});