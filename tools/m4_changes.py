"""Milestone 4 code changes, one function per maintenance request.
Run: python tools/m4_changes.py MR-09 MR-11 ...
"""
import sys

from patch import sub


def mr09():
    """Hash passwords; verify with password_verify; hide password columns."""
    # --- patient login (func.php)
    sub('func.php', """	$query="select * from patreg where email='$email' and password='$password';";
	$result=mysqli_query($con,$query);
	if(mysqli_num_rows($result)==1)
	{
		while($row=mysqli_fetch_array($result,MYSQLI_ASSOC)){""", """	// MR-09: look the patient up by email only, then verify the (hashed) password
	require_once('include/passwords.php');
	$stmt=$con->prepare("select * from patreg where email=?");
	$stmt->bind_param('s',$email);
	$stmt->execute();
	$row=$stmt->get_result()->fetch_assoc();
	if($row && hms_verify_password($con,$password,$row['password'],'patreg','email',$row['email']))
	{
		{""")
    # --- doctor login (func1.php)
    sub('func1.php', """	$query="select * from doctb where username='$dname' and password='$dpass';";
	$result=mysqli_query($con,$query);
	if(mysqli_num_rows($result)==1)
	{
    while($row=mysqli_fetch_array($result,MYSQLI_ASSOC)){""", """	// MR-09: verify the (hashed) password instead of comparing plain text in SQL
	require_once('include/passwords.php');
	$stmt=$con->prepare("select * from doctb where username=?");
	$stmt->bind_param('s',$dname);
	$stmt->execute();
	$row=$stmt->get_result()->fetch_assoc();
	if($row && hms_verify_password($con,$dpass,$row['password'],'doctb','username',$row['username']))
	{
    {""")
    # --- admin login (func3.php)
    sub('func3.php', """	$query="select * from admintb where username='$username' and password='$password';";
	$result=mysqli_query($con,$query);
	if(mysqli_num_rows($result)==1)
	{""", """	// MR-09: verify the (hashed) password
	require_once('include/passwords.php');
	$stmt=$con->prepare("select * from admintb where username=?");
	$stmt->bind_param('s',$username);
	$stmt->execute();
	$row=$stmt->get_result()->fetch_assoc();
	if($row && hms_verify_password($con,$password,$row['password'],'admintb','username',$row['username']))
	{""")
    # --- registration stores a hash (func2.php)
    sub('func2.php', """  if($password==$cpassword){
  	$query="insert into patreg(fname,lname,gender,email,contact,password,cpassword) values ('$fname','$lname','$gender','$email','$contact','$password','$cpassword');";
    $result=mysqli_query($con,$query);""", """  if($password==$cpassword){
    // MR-09: store a bcrypt hash; the confirmation copy (cpassword) is no longer kept
    require_once('include/passwords.php');
    $hash=hms_hash_password($password);
    $empty='';
    $stmt=$con->prepare("insert into patreg(fname,lname,gender,email,contact,password,cpassword) values (?,?,?,?,?,?,?)");
    $stmt->bind_param('sssssss',$fname,$lname,$gender,$email,$contact,$hash,$empty);
    $result=$stmt->execute();""")
    # --- admin adds a doctor with a hashed password (admin-panel1.php)
    sub('admin-panel1.php', """  $query="insert into doctb(username,password,email,spec,docFees)values('$doctor','$dpassword','$demail','$spec','$docFees')";
  $result=mysqli_query($con,$query);""", """  // MR-09: hashed password, prepared statement
  require_once('include/passwords.php');
  $dhash=hms_hash_password($dpassword);
  $stmt=$con->prepare("insert into doctb(username,password,email,spec,docFees) values (?,?,?,?,?)");
  $stmt->bind_param('ssssi',$doctor,$dhash,$demail,$spec,$docFees);
  $result=$stmt->execute();""")
    # --- hide password columns in admin lists and searches
    sub('admin-panel1.php', """                    <th scope="col">Email</th>
                    <th scope="col">Password</th>
                    <th scope="col">Fees</th>""", """                    <th scope="col">Email</th>
                    <th scope="col">Fees</th>""")
    sub('admin-panel1.php', """                        <td>$email</td>
                        <td>$password</td>
                        <td>$docFees</td>""", """                        <td>$email</td>
                        <td>$docFees</td>""")
    sub('admin-panel1.php', """                    <th scope="col">Contact</th>
                    <th scope="col">Password</th>""", """                    <th scope="col">Contact</th>""")
    sub('admin-panel1.php', """                        <td>$contact</td>
                        <td>$password</td>""", """                        <td>$contact</td>""")
    sub('doctorsearch.php', """      <th scope='col'>Password</th>
""", "")
    sub('doctorsearch.php', """          <td>$password</td>
""", "")
    sub('patientsearch.php', """      <th scope='col'>Password</th>
""", "")
    sub('patientsearch.php', """          <td>$password</td>
""", "")


def mr11():
    """PHP 8: searches with no result accessed offsets on null (warnings + wrong branch)."""
    sub('doctorsearch.php', """  if($row['username']=="" & $row['password']=="" & $row['email']=="" & $row['docFees']==""){""",
        """  if(!$row){ // MR-11: PHP 8 - no row means no match""")
    sub('patientsearch.php', """  if($row['lname']=="" & $row['email']=="" & $row['contact']=="" & $row['password']==""){""",
        """  if(!$row){ // MR-11: PHP 8 - no row means no match""")


def mr12():
    """Booking form: robust fee lookup, reset doctor on specialization change,
    no past dates, and mark already-booked times before submitting."""
    sub('admin-panel.php', """              document.getElementById('doctor').onchange = function updateFees(e) {
                var selection = document.querySelector(`[value=${this.value}]`).getAttribute('data-value');
                document.getElementById('docFees').value = selection;
              };""", """              // MR-12: read the fee from the selected option itself; the old
              // querySelector(`[value=${name}]`) threw for names with spaces or dots
              document.getElementById('doctor').onchange = function updateFees(e) {
                var opt = this.options[this.selectedIndex];
                document.getElementById('docFees').value = opt ? opt.getAttribute('data-value') : '';
                refreshSlots();
              };""")
    sub('admin-panel.php', """                        docs.forEach((el, ind, arr)=>{
                          arr[ind].setAttribute("style","");
                          if (el.getAttribute("data-spec") != spec ) {
                            arr[ind].setAttribute("style","display: none");
                          }
                        });""", """                        docs.forEach((el, ind, arr)=>{
                          arr[ind].setAttribute("style","");
                          if (el.getAttribute("data-spec") != spec ) {
                            arr[ind].setAttribute("style","display: none");
                          }
                        });
                        // MR-12: a doctor of another specialization must not stay selected (hidden)
                        document.getElementById('doctor').selectedIndex = 0;
                        document.getElementById('docFees').value = '';
                        refreshSlots();""")
    sub('admin-panel.php', """<input type="date" class="form-control datepicker" name="appdate">""",
        """<input type="date" class="form-control datepicker" name="appdate" id="appdate" min="<?php echo date('Y-m-d'); ?>" onchange="refreshSlots()" required>""")
    sub('admin-panel.php', """                      <option value="16:00:00">4:00 PM</option>
                    </select>
""", """                      <option value="16:00:00">4:00 PM</option>
                    </select>
                    <small id="slotHint" class="form-text text-muted"></small>
                    <script>
                      // MR-12: show which times are already taken for the chosen doctor and date
                      function refreshSlots() {
                        var doc = document.getElementById('doctor').value;
                        var date = document.getElementById('appdate').value;
                        var sel = document.getElementById('apptime');
                        var hint = document.getElementById('slotHint');
                        [...sel.options].forEach(function (o) {
                          if (!o.value) return;
                          o.disabled = false;
                          o.textContent = o.textContent.replace(' (booked)', '');
                        });
                        hint.textContent = '';
                        if (!doc || !date) return;
                        fetch('slots.php?doctor=' + encodeURIComponent(doc) + '&date=' + encodeURIComponent(date))
                          .then(function (r) { return r.json(); })
                          .then(function (data) {
                            var n = 0;
                            [...sel.options].forEach(function (o) {
                              if (o.value && data.booked.indexOf(o.value) !== -1) {
                                o.disabled = true; o.textContent += ' (booked)'; n++;
                                if (sel.value === o.value) sel.selectedIndex = 0;
                              }
                            });
                            hint.textContent = n ? n + ' of 5 times are already booked for this doctor on this day.'
                                                 : 'All times are free for this doctor on this day.';
                          });
                      }
                    </script>
""")


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        globals()[arg.lower().replace("-", "")]()
        print("applied", arg)
