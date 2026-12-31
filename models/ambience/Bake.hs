-- Run from the NeoMusic checkout with the Terra II models/ambience path.
-- These short scores use single oscillators, gain, gate and endpoint glides.
import Control.Monad (forM)
import Data.List (intercalate)
import qualified Data.Map.Strict as M
import NeoMusic.Language (Document(..), loadDocument)
import NeoMusic.Pitch (freq, ratio)
import NeoMusic.Score
import System.Environment (getArgs)
import System.FilePath ((</>))
import System.Exit (die)

wave :: String -> Int
wave name = maybe (error ("unsupported QOS oscillator: " ++ name)) id
  (lookup name [("sine",0),("square",1),("triangle",2),("noise",3),("saw",4)] :: Maybe Int)

bake :: FilePath -> String -> IO String
bake root name = do
  doc <- loadDocument [] (root </> name ++ ".neomusic") >>= either die pure
  either die pure (validate (performance doc) (score doc))
  let perf = performance doc
      song = score doc
      ms b = round (1000 * beatSeconds perf song b) :: Int
      tone part note =
        let e = event part
            inst = instruments perf M.! instrument part
            start = onset part + lag e
            len = dur e * gate e
            tuningRatio = ratio (tuning inst)
            stepsPerCent = log 2 / (1200 * log tuningRatio)
            bend u = valueAt stepsPerCent (fromRational len) u (pitchShift e)
            hz u = round (freq (tuning inst) note * tuningRatio ** bend u) :: Int
            vol = round (1000 * gain inst * vel e) :: Int
        in show (wave (instrument part),hz 0,hz 1,ms (start + len) - ms start,vol,ms start)
  (_, events) <- either die pure (flatten song)
  pure (name ++ " = [" ++ intercalate ", " [tone part note | part <- events, note <- pitches (event part)] ++ "].")

main :: IO ()
main = do
  [root] <- getArgs
  parts <- forM ["truck","tank","angels","river","ripples","recIdle","recWalker","recDrill","recFrame","recEngine","recRatchet",
                 "repIdle","empIdle","netIdle",
                 "repAttack","repAbility","empAttack","empAbility",
                 "netAttack","netAbility","angAttack","angAbility","metalHit","airShort","laserHit","gravityHit",
                 "hiveIdle","hiveHatch","hiveBite","hiveSpit","hiveWing","hiveCrush","hivePulse","hiveMolt","hiveImpact","hiveRupture",
                 "scavSpawn","scavIdle","scavAttack","scavDeath",
                 "raiderSpawn","raiderIdle","raiderAttack","raiderDeath",
                 "bruteSpawn","bruteIdle","bruteAttack","bruteDeath"] (bake root)
  writeFile (root </> "../../src/ambienttones.fpr") (unlines ("# Generated from models/ambience/*.neomusic by Bake.hs." : parts))
