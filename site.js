(function () {
  // Email link is assembled here so the address is not in the page source as plain text.
  var mail = document.getElementById("email");
  if (mail) {
    var addr = mail.dataset.user + "@" + mail.dataset.host;
    mail.href = "mailto:" + addr;
    mail.textContent = addr;
  }
})();
