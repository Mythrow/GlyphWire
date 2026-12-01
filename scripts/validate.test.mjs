import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { validateStory, validateRegistry, validateRepository } from "./validate.mjs";
const story = () => JSON.parse(readFileSync(new URL("../stories/tariff-preview.json", import.meta.url)));
const registry = () => ({schemaVersion:1,items:[{id:"GW-900",eventKey:"synthetic-validation-event",title:"Synthetic validation fixture",status:"preview",provenance:"unverified",sourceUrls:[],eventDate:null,storyPath:"stories/tariff-preview.json",publication:{ownerApproved:false,uploadedAt:null,scheduledAt:null,publishedAt:null,youtubeUrl:null}}]});
test("empty live news registry is valid",()=>assert.equal(validateRegistry({schemaVersion:1,items:[]}),true));
test("current repository", () => assert.equal(validateRepository(), true));
test("valid provisional story", () => assert.equal(validateStory(story()), true));
test("reject repeated or out-of-range timings", () => {
  const s=story(); s.topics[1].startFrame=s.topics[0].startFrame; assert.throws(()=>validateStory(s), /ordered/);
  s.topics[1].startFrame=1440; assert.throws(()=>validateStory(s), /ordered/);
});
test("reject unsupported flags", () => {
  const s=story(); s.topics[0].hero.partners[0]="ZZ"; assert.throws(()=>validateStory(s), /flags/);
});
test("reject fabricated aligned status", () => {
  const s=story(); s.timingStatus="aligned"; assert.throws(()=>validateStory(s), /SHA-256/);
});
test("reject duplicate events", () => {
  const r=registry(); r.items.push({...r.items[0], id:"GW-999"}); assert.throws(()=>validateRegistry(r,story), /event key/);
});
test("reject unapproved release", () => {
  const r=registry(); r.items[0].status="published"; assert.throws(()=>validateRegistry(r,story), /approval/);
});
test("reject unsafe audio path", () => {
  const s=story(); s.audioPath="private/../voice.wav"; assert.throws(()=>validateStory(s), /private relative/);
});

test("60fps cues preserve 24-second tariff timing",()=>{const s=story();assert.deepEqual(s.topics.map(t=>t.startFrame),[270,540,810,990]);assert.deepEqual(s.topics.map(t=>t.startFrame/60),[4.5,9,13.5,16.5]);});
