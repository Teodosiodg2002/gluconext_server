import type { AuthPort } from '../../domain/port/AuthPort';

class LoginUseCase {
    private readonly authPort: AuthPort;
    
    constructor(authPort: AuthPort) {
        this.authPort = authPort;
    }

    async execute(): Promise<void> {
        await this.authPort.login();
    }
}

export { LoginUseCase };