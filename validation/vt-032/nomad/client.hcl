# VT-032, step 3, WP-10, item 4: the client agent of the trial of Nomad,
# the job host. It registers with the server at 127.0.0.1:4647. Its ports
# differ from those of the server, which runs on the same guest. On
# OpenBSD, only the driver raw_exec can run a task, and it is disabled by
# default (documentation "nomad-raw-exec", "nomad-exec").

name      = "vt032-client"
data_dir  = "/var/nomad/client"
bind_addr = "127.0.0.1"

disable_update_check = true

# Second attempt: the block "advertise", as in server.hcl, with the ports
# of this agent. This is the only change of the file.
advertise {
  http = "127.0.0.1:4656"
  rpc  = "127.0.0.1:4657"
  serf = "127.0.0.1:4658"
}

ports {
  http = 4656
  rpc  = 4657
  serf = 4658
}

server {
  enabled = false
}

client {
  enabled = true
  servers = ["127.0.0.1:4647"]
}

plugin "raw_exec" {
  config {
    enabled = true
  }
}
