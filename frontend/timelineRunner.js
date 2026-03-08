function runTimeline(timeline) {
  timeline.forEach(item => {
    setTimeout(() => {
      if(CharacterInteractionManager[item.action]){
        CharacterInteractionManager[item.action]();
      }
    }, item.time * 1000);
  });
}