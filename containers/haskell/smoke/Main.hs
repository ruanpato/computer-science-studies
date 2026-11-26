module Main (main) where

greeting :: String -> String
greeting name = "hello from " ++ name

main :: IO ()
main = do
  putStrLn (greeting "Haskell")
  if greeting "GHC" == "hello from GHC" then putStrLn "check: ok" else error "greeting is wrong"
