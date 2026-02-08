import type { AuthPort } from '../../domain/port/AuthPort';

class GetTokenUseCase {

    private readonly authPort: AuthPort;

    constructor(authPort: AuthPort) {
        this.authPort = authPort;
    }

    execute(): string | undefined {
        return this.authPort.getToken();
    }
}

export { GetTokenUseCase };
