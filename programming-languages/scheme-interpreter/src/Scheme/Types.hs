-- | What a program is after the expansion and what it works on while it runs: expressions, values and
-- environments. The three need each other, because a closure is a value that holds an expression and the
-- environment where it was made.
module Scheme.Types
  ( Expression (..),
    Lambda (..),
    Body (..),
    Value (..),
    Arity (..),
    Environment (..),
    Frame,
    Machine (..),
    SchemeError (..),
    ExitRequest (..),
    failAt,
    failure,
    number,
    string,
    boolean,
    cons,
    fromList,
    toList,
    appendTo,
    fromDatum,
    toDatum,
    written,
    displayed,
    shortened,
    isTrue,
  )
where

import Control.Exception (Exception, throwIO)
import Control.Monad (foldM)
import Data.IORef (IORef)
import Data.Map.Strict (Map)
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Unique (Unique, newUnique)
import Scheme.Datum
import Scheme.Number (Number)
import Scheme.Printer
import System.Exit (ExitCode)

-- | The core of the language. The expander writes every other form with these.
data Expression
  = Literal Value
  | Variable Position Name
  | Assign Position Name Expression
  | Define Name Expression
  | If Expression Expression Expression
  | Function Lambda
  | Sequence [Expression]
  | Call Position Expression [Expression]

data Lambda = Lambda
  { lambdaName :: Maybe Name,
    lambdaParameters :: [Name],
    -- | The parameter that takes the list of the arguments left.
    lambdaRest :: Maybe Name,
    lambdaBody :: Body
  }

-- | The names that the body defines, which have a frame of their own, and the body itself.
data Body = Body [Name] Expression

data Value
  = Constant !Atom
  | Empty
  | -- | Pairs never change, so a list can be shared freely. The identity is for @eq?@.
    Pair !Unique !Value !Value
  | -- | A procedure made by @lambda@: its code and the environment where it was made.
    Closure !Unique !Lambda !Environment
  | Primitive !Name !Arity (Machine -> [Value] -> IO Value)
  | -- | What a form gives when it has nothing to say. The session does not print it.
    Unspecified
  | -- | A variable of a body before its definition runs. No expression gives this value.
    Unassigned

-- | The smallest number of arguments, and the largest when there is one.
data Arity = Arity !Int !(Maybe Int)

-- | Where the names of an expression are looked up: the frames of the procedures around it, from the
-- innermost out, and the global one at the end.
data Environment
  = Global !(IORef Frame)
  | Local !Frame !Environment

-- | Each variable is a cell that @set!@ can change. Every closure that sees the frame sees the change.
type Frame = Map Name (IORef Value)

-- | What a running program can reach besides its environment.
data Machine = Machine
  { machineGlobals :: IORef Frame,
    machineOutput :: Text -> IO (),
    -- | The last call that started in code with positions: where an error of a primitive is reported.
    machineCall :: IORef Position
  }

-- | An error of the program. Without a position, it belongs to the call in 'machineCall'.
data SchemeError = SchemeError (Maybe Position) Text
  deriving (Show)

instance Exception SchemeError

-- | The program asked to end with @exit@.
newtype ExitRequest = ExitRequest ExitCode
  deriving (Show)

instance Exception ExitRequest

failAt :: Position -> Text -> IO a
failAt position = throwIO . SchemeError (if position == noPosition then Nothing else Just position)

failure :: Text -> IO a
failure = throwIO . SchemeError Nothing

number :: Number -> Value
number = Constant . Number

string :: Text -> Value
string = Constant . String

boolean :: Bool -> Value
boolean = Constant . Boolean

-- | Everything but @#f@ counts as true.
isTrue :: Value -> Bool
isTrue (Constant (Boolean False)) = False
isTrue _ = True

cons :: Value -> Value -> IO Value
cons first rest = do
  identity <- newUnique
  pure (Pair identity first rest)

fromList :: [Value] -> IO Value
fromList = appendTo Empty

appendTo :: Value -> [Value] -> IO Value
appendTo end = foldM (flip cons) end . reverse

-- | The elements of a list, or nothing when the value is not a list or does not end in @()@.
toList :: Value -> Maybe [Value]
toList value = case unlist value of
  (items, Empty) -> Just items
  _ -> Nothing

-- | The elements of the pairs of a value and what comes after the last one.
unlist :: Value -> ([Value], Value)
unlist = go []
  where
    go reversed (Pair _ first rest) = go (first : reversed) rest
    go reversed end = (reverse reversed, end)

-- | The value of a quoted datum.
fromDatum :: Datum -> IO Value
fromDatum (Atom _ atom) = pure (Constant atom)
fromDatum (List _ items end) = do
  values <- mapM fromDatum items
  final <- maybe (pure Empty) fromDatum end
  appendTo final values

-- | The datum that the printer writes for a value.
toDatum :: Value -> Datum
toDatum value = case value of
  Constant atom -> Atom noPosition atom
  Empty -> list []
  Pair {} -> case unlist value of
    (items, Empty) -> list (map toDatum items)
    (items, end) -> List noPosition (map toDatum items) (Just (toDatum end))
  Closure _ lambda _ -> opaque (maybe "#<procedure>" named (lambdaName lambda))
  Primitive name _ _ -> opaque (named name)
  Unspecified -> opaque "#<unspecified>"
  Unassigned -> opaque "#<unassigned>"
  where
    opaque = Atom noPosition . Opaque
    named name = "#<procedure " <> name <> ">"

-- | The text of a value, as @write@ gives it.
written :: Value -> Text
written = Text.pack . printDatum Write . toDatum

-- | The text of a value, as @display@ gives it.
displayed :: Value -> Text
displayed = Text.pack . printDatum Display . toDatum

-- | The text of a value for a message, cut when it is long.
shortened :: Value -> Text
shortened value = case splitAt 60 (printDatum Write (toDatum value)) of
  (start, "") -> Text.pack start
  (start, _) -> Text.pack (take 57 start) <> "..."
