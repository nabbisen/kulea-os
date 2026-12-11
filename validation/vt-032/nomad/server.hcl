# VT-032, step 3, WP-10, item 4: the server agent of the trial of Nomad
# (review of H-001-05, section 7). The server and the client are two
# processes with one configuration file each, on the loopback interface of
# the guest. Keys: the documentation "nomad-config" and
# "nomad-config-server" of evidence/scheduler-docs.txt.

name      = "vt032-server"
data_dir  = "/var/nomad/server"
bind_addr = "127.0.0.1"

# The default is false: the agent would check for updates on the internet.
disable_update_check = true

ports {
  http = 4646
  rpc  = 4647
  serf = 4648
}

server {
  enabled          = true
  bootstrap_expect = 1
}

client {
  enabled = false
}
