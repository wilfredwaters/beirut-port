// The tour of "Beirut: Six Years in Hangar 12": one step per control, in the order a reader meets them.
// Engine: tour.js (shared with the other apps). Each step sets its own scene through window.APP,
// so Back and Next work in any order.
(function(){
'use strict';
var STEPS = [
  {at:'#map', say:'Hangar 12, in the port of Beirut. The gold circle counts the years 2,750 tonnes of ammonium nitrate sat inside it; the pale shapes are the buildings around the port.',
    act:function(){ APP.tab('legendPane'); APP.tab('tabNow'); APP.step('letter6'); }},
  {at:'#play', say:'Play runs the story from 2013, one step per event: the voyage, the warnings, the blast, and the investigation since.'},
  {at:'#speed', say:'Change the playback speed: 1, 2, 4 or half speed.', click:true},
  {at:'#back', say:'Step back or forward one event at a time. Paused, a step shows its lines complete.'},
  {at:'#chart', say:'The timeline. Triangles are warnings; the gold band fills as the cargo sits in hangar 12; the red bar is the blast. Click a date to go there.'},
  {at:'#stats', say:'Running totals to the step on show. A gold dot marks a number this step changed.'},
  {at:'#card', say:'What happened, in plain words, with every source linked, and video or pictures where they exist.'},
  {at:'#map', say:'Gold lines are warnings from one office to another; pink lines the answers. Here: customs writes to the judge for the sixth time, and gets the same answer.',
    act:function(){ APP.step('letter6'); }},
  {at:'#map', say:'The blast\'s reach in rings: the crater, Saint George Hospital under 1 km away, and homes damaged 10 km away.',
    act:function(){ APP.step('blast'); }},
  {at:'#tabDet', say:'Details shows everything about what you point at or click: here, every warning letter so far.',
    act:function(){ APP.flow('letter6'); }},
  {at:'#key', say:'The legend is the layer list. Tap a kind of line or of evidence to hide it.',
    act:function(){ APP.reset(); APP.tab('legendPane'); }},
  {at:'#tools', say:'Follow keeps the camera on the story; turn it off to move the map yourself. My location draws the blast\'s rings around you.'},
  {at:'#nav', say:'Turn, tilt and zoom. Hold a button to keep going. The arrow keys pan; Shift and the arrows turn and tilt; + and - zoom.'},
  {at:'#langBtn', say:'Switch between English and Arabic.'},
  {at:'#aboutBtn', say:'Where every number comes from, and what is not known.'}
];

function start(){ document.getElementById('intro').style.display = 'none'; Tour.start(STEPS, {seen:'beirut-tour-seen', done:function(){ APP.reset(); }}); }
['tourBtn', 'introTour', 'tourTop'].forEach(function(id){ document.getElementById(id).addEventListener('click', start); });
})();
