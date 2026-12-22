"use strict";
/* A demonstração não deve ser embutida em página de terceiro. */
if (window.top !== window.self) {
  window.top.location = window.self.location.href;
}
