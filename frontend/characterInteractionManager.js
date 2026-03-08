const CharacterInteractionManager = {
  getCharacter: function() {
    return document.getElementById('character');
  },

  startLooking: function() {
    const char = this.getCharacter();
    if(char) {
      char.classList.add('looking');
      char.classList.remove('writing', 'moving');
    }
  },

  startWriting: function() {
    const char = this.getCharacter();
    if(char) {
      char.classList.add('writing');
      char.classList.remove('looking', 'moving');
    }
  },

  startMoving: function() {
    const char = this.getCharacter();
    if(char) {
      char.classList.add('moving');
      char.classList.remove('looking', 'writing');
    }
  },

  exposeBody: function() {
    const char = this.getCharacter();
    if(char) {
      char.classList.add('nsfw-expose');
    }
  },

  simulateTouch: function() {
    const char = this.getCharacter();
    if(char) {
      char.classList.add('nsfw-touch');
    }
  },

  resetCharacter: function() {
    const char = this.getCharacter();
    if(char) {
      char.className = 'character-model'; // removes all other classes
    }
  }
};