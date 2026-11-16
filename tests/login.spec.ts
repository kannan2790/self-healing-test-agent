import { test, expect } from '@playwright/test';
import { LoginPage } from '../pages/LoginPage';
import { InventoryPage } from '../pages/InventoryPage';

test.describe('login', () => {
    test('standard user can log in', async ({ page }) => {
        const login = new LoginPage(page);
        const inventory = new InventoryPage(page);
        await login.goto();
        await login.login('standard_user', 'secret_sauce');
        await expect(page).toHaveURL(/inventory\.html/);
        await expect(inventory.title).toHaveText('Products');
    });

    test('locked out user sees an error', async ({ page }) => {
        const login = new LoginPage(page);
        await login.goto();
        await login.login('locked_out_user', 'secret_sauce');
        await expect(login.error).toContainText('Sorry, this user has been locked out');
    });

    test('wrong password shows an error', async ({ page }) => {
        const login = new LoginPage(page);
        await login.goto();
        await login.login('standard_user', 'wrong_password');
        await expect(login.error).toContainText('Username and password do not match');
    });

    test('user can log out', async ({ page }) => {
        const login = new LoginPage(page);
        const inventory = new InventoryPage(page);
        await login.goto();
        await login.login('standard_user', 'secret_sauce');
        await inventory.logout();
        await expect(page).toHaveURL(/^https?:\/\/[^/]+\/$/);
    });
});