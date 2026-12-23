# VT-012: the test accounts of the session guest and their passwords. Read
# with ". $DIR/job-accounts.sh" by a job. Test data, stated in the record.
#
# Each password is written here in two parts, which are joined when the job
# runs, so that no file of the guest holds a whole password except the
# password database, which holds a hash (design.md, section 2.13).
#
#   tester   the session user, administrator (member of wheel)
#   adm2     a second administrator
#   std1     a standard account, the target of OP-14
#   second   a standard account, the second session user

PW_TESTER=Quern7; PW_TESTER=${PW_TESTER}Lattice
PW_ADM2=Tamarisk4; PW_ADM2=${PW_ADM2}Vole
PW_STD1=Brindle9; PW_STD1=${PW_STD1}Oakum
PW_SECOND=Fennec8; PW_SECOND=${PW_SECOND}Pumice
# set by the rows (OP-14, K-5), and a password that no account has
PW_STD1_NEW=Sallow3; PW_STD1_NEW=${PW_STD1_NEW}Cobweb
PW_SECOND_NEW=Gannet6; PW_SECOND_NEW=${PW_SECOND_NEW}Thistle
PW_WRONG=Murrey5; PW_WRONG=${PW_WRONG}Anvil
