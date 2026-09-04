import sshtunnel


class SSHTunnel:
    def __init__(self, ssh_host, ssh_port, target_host, target_port, ssh_username=None, ssh_password=None, ssh_pkey=None):
        self.ssh_host = ssh_host
        self.ssh_port = ssh_port
        self.ssh_username = ssh_username
        self.ssh_password = ssh_password
        self.ssh_pkey = ssh_pkey
        self.target_host = target_host
        self.target_port = target_port
        self.tunnel = None

    def __enter__(self):
        self.open_ssh_tunnel()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close_ssh_tunnel()

    def open_ssh_tunnel(self):
        # Create SSH tunnel
        self.tunnel = sshtunnel.SSHTunnelForwarder(
            (self.ssh_host, self.ssh_port),
            ssh_username=self.ssh_username,
            ssh_password=self.ssh_password,
            ssh_pkey=self.ssh_pkey,
            remote_bind_address=(self.target_host, self.target_port),
            local_bind_address=('0.0.0.0', 0)  # Bind to a random local port
        )
        self.tunnel.start()

    def get_local_port(self):
        return self.tunnel.local_bind_port

    def close_ssh_tunnel(self):
        if self.tunnel:
            try:
                self.tunnel.stop()
            except BaseException as e:  # Catch all exceptions that inherit from BaseException
                print(f"Error while stopping SSH tunnel: {e}")
            finally:
                self.tunnel = None  # Ensure the tunnel is set to None

    def __del__(self):
        try:
            self.close_ssh_tunnel()
        except Exception as e:  # Catch any exception to avoid issues during object destruction
            print(f"Error in __del__ while closing SSH tunnel: {e}")