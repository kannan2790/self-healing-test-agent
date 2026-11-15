import type { Page, Locator } from "@playwright/test";
import { L } from '../locators/selectors';

export class LoginPage {
    readonly error: Locator;

    constructor(private readonly page: Page) {
        this.error = page.locator(L.login.error);
    }

    async goto(): Promise<void> {
        await this.page.goto('/');
    }

    async login(username: string, password: string): Promise<void> {
        await this.page.locator(L.login.username).fill(username);
        await this.page.locator(L.login.password).fill(password);
        await this.page.locator(L.login.submit).click();
    }
}
