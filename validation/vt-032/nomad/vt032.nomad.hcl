# VT-032, step 3, WP-10, item 4: the batch job of the trial of Nomad. Two
# groups, each with one task that runs one target of the Makefile beside
# this file: "pass" ends with status 0, "fail" with an error (the control,
# design rule 6). No restart and no rescheduling, so that a failure stays
# a failure.

job "vt032" {
  datacenters = ["dc1"]
  type        = "batch"

  group "pass" {
    restart {
      attempts = 0
      mode     = "fail"
    }
    reschedule {
      attempts  = 0
      unlimited = false
    }
    task "pass" {
      driver = "raw_exec"
      config {
        command = "/usr/bin/make"
        args    = ["-f", "/tmp/rig-nomad/Makefile", "pass"]
      }
    }
  }

  group "fail" {
    restart {
      attempts = 0
      mode     = "fail"
    }
    reschedule {
      attempts  = 0
      unlimited = false
    }
    task "fail" {
      driver = "raw_exec"
      config {
        command = "/usr/bin/make"
        args    = ["-f", "/tmp/rig-nomad/Makefile", "fail"]
      }
    }
  }
}
